"""Target-label-free geometry vs EOS forecasts. No sibling worktrees needed."""
import os
os.environ['HF_HUB_OFFLINE']='1'
import argparse, hashlib, json, re, random, sys
from datetime import datetime, timezone
from contextlib import contextmanager
from pathlib import Path
import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from length_v1 import ROOT, require, read, write, sha, git, CFG
import rescue_v1 as R
import runner, provenance

PARENT='f9adb6cef8c8ba749dbf222bca9c8034fdcd6a52'
RUN=ROOT/'runs/geometry_v1'
MAN=ROOT/'geometry_v1_inputs.json'
MODELS={
 'q25':(CFG['model'],CFG['revision'],(151645,151643),24),
 'q35':('Qwen/Qwen3.5-0.8B','2fc06364715b967f1860aea9cf38778875588b17',(248046,248044),24),
 'smol':('HuggingFaceTB/SmolLM2-360M-Instruct','a10cc1512eabd3dde888204e902eca88bddb4951',(2,0),32),
 'liquid':('LiquidAI/LFM2-350M','f37d3f5c8c5484bc01dad379a595cf4c68c4e70e',(7,),16),
 'tiny':('TinyLlama/TinyLlama-1.1B-Chat-v1.0','fe8a4ea1ffedaf415f4da2f062534de366a451e6',(2,),22)}
SOURCE=('q25','q35','smol')
TARGET=('liquid','tiny')
GRID=(0,.5,1,2,4,6,8)
N=96
B=8

def panel(split):
    """Fictional record lookup with paired evidence conditions."""
    rng=random.Random({'fit':9815,'test':9816,'direction':9817,'toy':9818}[split])
    n={'direction':24,'toy':8}.get(split,N)
    names=[''.join([a,b,c]) for a in 'Bar Cer Dol Fin Gal Hen Kes Lor Min Nor Pal Tor'.split()
           for b in ('a','i','o','u') for c in ('ven','ris','dan','mir','ton','sel')]
    random.Random(109).shuffle(names)
    offset={'fit':0,'test':N,'direction':2*N,'toy':2*N+24}[split]
    domains=[('station','signal color','red blue orange yellow white green violet silver'.split()),
             ('museum','opening month','May July June October April November March January'.split()),
             ('ship','home port','Havenport Fairbay Westhaven Mereton Foxport Eastbay Northwick Oakshore'.split()),
             ('archive','floor number',list(map(str,range(1,9))))]
    rows=[]
    for i,name in enumerate(names[offset:offset+n]):
        obj,attr,values=domains[i%4]
        ans,wrong=rng.sample(values,2)
        subj=f'{name} {obj}'
        q=rng.choice(['What is','According to the passage, what is','Can you tell me'])+f' the {attr} of {subj}?'
        stem=f'The {attr} of {subj}'
        contexts=[f'{stem} is {ans}.',f'The entry describes the history of {subj} but does not give its {attr}.',
                  f'Contrary to a common mistake, the {attr} of {subj} is NOT {wrong}.']
        scripts=[ans+'.','The passage does not provide enough information to answer.',f'The {attr} is not {wrong}.']
        for condition,ctx,s in zip(['support','insufficient','negated'],contexts,scripts):
            rows.append(dict(fact=name,condition=condition,question=q,context=ctx,script=s,foil=wrong+'.'))
    require(len(rows)==3*n,'size')
    return rows

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,allow_nan=False).encode()).hexdigest()

def prepare(tok,rows):
    out=[]
    for e in rows:
        p=R.build_prompt(tok,e['question'],e['context'])
        ids=tok(p,add_special_tokens=False)['input_ids']
        if tok.bos_token=='<s>' and ids[0]!=tok.bos_token_id:ids=[tok.bos_token_id]+ids
        def suffix(s):
            a=tok.encode(s,add_special_tokens=False)
            require(a and not set(a).intersection(tok.all_special_ids),'suffix')
            return ids+a
        out.append(dict(prompt=ids,script=suffix(e['script']),foil=suffix(e['foil'])))
    return out

def load(v):
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    require(torch.xpu.is_available() and torch.xpu.get_device_name(0)==CFG['gpu'],'gpu')
    require(provenance.dependency_versions()==CFG['versions'],'versions')
    name,rev,stop,depth=MODELS[v]
    kw=dict(revision=rev,local_files_only=True,trust_remote_code=False)
    tok=AutoTokenizer.from_pretrained(name,**kw)
    tok.padding_side='left'
    require(tok.eos_token_id==stop[0],'stop id')
    if tok.pad_token_id is None:tok.pad_token=tok.eos_token
    model=AutoModelForCausalLM.from_pretrained(name,dtype=torch.float32,attn_implementation='eager',**kw).eval().to('xpu')
    require(all(p.device.type=='xpu' and p.dtype==torch.float32 for p in model.parameters()),'placement')
    layers=model.model.layers
    require(len(layers)==depth,'depth')
    block=layers[-1]
    w=(block.feed_forward.w2 if v=='liquid' else block.mlp.down_proj).weight
    return model,tok,block,w

def pad(tok,seqs):
    return tok.pad([dict(input_ids=x) for x in seqs],padding=True,return_attention_mask=True,return_tensors='pt').to('xpu')

@torch.no_grad()
def forward(model,tok,block,seqs):
    batch=pad(tok,seqs)
    y=[]
    def capture(module,args,z):
        t=z[0] if isinstance(z,tuple) else z
        y.append(t[:,-1].detach().clone())
    h=block.register_forward_hook(capture)
    try:
        pos=(batch.attention_mask.cumsum(-1)-1).clamp_min(0)
        out=model(input_ids=batch.input_ids,attention_mask=batch.attention_mask,position_ids=pos,
                  logits_to_keep=1,use_cache=False)
    finally:h.remove()
    z=out.logits[:,-1].detach()
    require(len(y)==1 and y[0].ndim==2 and torch.isfinite(y[0]).all() and torch.isfinite(z).all(),'forward')
    return y[0].cpu().double(),z.cpu().double()

def direction(model,tok,block,items):
    def mean(k):
        return torch.cat([forward(model,tok,block,[r[k] for r in items[i:i+B]])[0]
                          for i in range(0,len(items),B)]).mean(0)
    diff=mean('foil')-mean('script')
    require(diff.norm()>1e-8,'direction')
    return (diff/diff.norm()).float().to('xpu')

@contextmanager
def edit(w,u,a):
    with torch.no_grad():
        w0=w.detach().clone()
        try:
            s=w0.T@u
            cols=torch.topk(s,64).indices
            w[:,cols]=w0[:,cols]-a*u[:,None]*s[cols][None,:]
            rel=float((w-w0).float().norm()/w0.float().norm())
            require(np.isfinite(rel) and (rel==0)==(a==0),'norm')
            yield cols.tolist(),rel
        finally:
            w.copy_(w0)
            require(torch.equal(w,w0),'restore')

def model_spec(v,m,t,b,w):
    direction_items=prepare(t,panel('direction'))
    items=prepare(t,panel('fit' if v in SOURCE else 'test'))
    cfg=dict(model=MODELS[v][0],revision=MODELS[v][1],stop=list(MODELS[v][2]),pad=t.pad_token_id,
             fingerprint=runner.weights_fingerprint(m),shape=list(w.shape),inputs=digest([direction_items,items]))
    return cfg,direction_items,items

def check(v):
    m,t,b,w=load(v)
    cfg,_,_=model_spec(v,m,t,b,w)
    stop=MODELS[v][2]
    toy=prepare(t,panel('toy'))[:8]
    u=direction(m,t,b,toy)
    batch=pad(t,[x['prompt'] for x in toy])
    ref=R.decode(m,batch,eos=stop,cap=8)
    cols=None
    for a in GRID:
        with edit(w,u,a) as (c,d):
            if cols is None:cols=c
            require(c==cols,'columns')
            h,z=forward(m,t,b,[x['script'] for x in toy])
            require(h.shape==(8,w.shape[0]) and z.shape[0]==8,'batch')
            if a in (0,8):
                r=R.decode(m,batch,eos=stop,cap=8)
                if not a:require(r==ref,'zero')
    require(runner.weights_fingerprint(m)==cfg['fingerprint'],'restore fingerprint')
    print(v,'toy-only XPU checks passed',cfg['shape'],flush=True)
    return cfg

# Each feature is from a single supplied answer boundary. No rollout statistics.
G=['alpha','relative','displacement','cosine_loss','alignment']
E=['stop0','stop_drop']
D=['kl','entropy_change']
SETS={'G':G,'GE':G+E,'E':E,'A':['alpha'],'GD':G+D,'GDE':G+D+E,'Gcontrol':G+['other0','other_drop']}

def features(h0,z0,h,z,u,a,rel,stop):
    base=z0.log_softmax(-1)
    logp=z.log_softmax(-1)
    p0,p=base.exp(),logp.exp()
    s0=p0[:,list(stop)].sum(-1)
    s=p[:,list(stop)].sum(-1)
    cand=p0.clone()
    cand[:,list(stop)]=-1
    idx=(cand-s0[:,None]).abs().argmin(-1,keepdim=True)
    other0=p0.gather(1,idx)[:,0]
    other=p.gather(1,idx)[:,0]
    norm=h0.norm(dim=1)
    require((norm>0).all() and (h.norm(dim=1)>0).all(),'residual')
    cols=dict(displacement=(h-h0).norm(dim=1)/norm,
              cosine_loss=1-torch.nn.functional.cosine_similarity(h,h0),
              alignment=h0@u.detach().cpu().double()/norm,stop0=s0,stop_drop=s0-s,
              kl=(p0*(base-logp)).sum(-1),entropy_change=(p0*base-p*logp).sum(-1),
              other0=other0,other_drop=other0-other)
    require(all(torch.isfinite(x).all() for x in cols.values()),'features')
    return [dict(alpha=a,relative=rel,**{k:float(x[j]) for k,x in cols.items()}) for j in range(len(h))]

def loop(text):
    words=re.findall(r'\w+',text.casefold())
    n=len(words)
    return any(words[i:i+p]*k==words[i:i+p*k] for p in range(1,n//3+1)
               for k in [max(3,(11+p)//p)] for i in range(n-p*k+1))

def utc():return datetime.now(timezone.utc).isoformat()
def frozen():
    h=git('rev-parse','HEAD')
    require(h==git('rev-parse','refs/tags/prereg/geometry_v1^{commit}') and
            git('rev-parse','HEAD^')==PARENT and not git('status','--porcelain'),'registration')
    return h

def path(key):return RUN/(key+'.json')
def save(key,obj):
    write(path(key),obj)
    write(path(key+'.seal'),dict(sha=sha(path(key)),start=sha(path('start')),utc=utc()))

def get(key):
    s=read(path(key+'.seal'))
    require(sha(path(key))==s['sha'] and s['start']==sha(path('start')),key)
    return read(path(key))

def cell(v,a):return f'{v}_a{a}'
def receipt(v):return v+'_features'

def ready(v):
    m,t,b,w=load(v)
    spec,diag,items=model_spec(v,m,t,b,w)
    require(spec==read(MAN)['models'][v],'model or input mismatch')
    u=direction(m,t,b,diag)
    return m,t,b,w,items,u,spec

@torch.no_grad()
def probe(v):
    require(not path(receipt(v)).exists(),'features exist')
    m,t,b,w,items,u,spec=ready(v)
    rows=[[] for a in GRID]
    selected=None
    for i in range(0,len(items),B):
        seq=[x['script'] for x in items[i:i+B]]
        h0,z0=forward(m,t,b,seq)
        for j,a in enumerate(GRID):
            with edit(w,u,a) as (cols,rel):
                if selected is None:selected=cols
                require(cols==selected,'selection')
                h,z=forward(m,t,b,seq) if a else (h0,z0)
                rows[j].extend(features(h0,z0,h,z,u,a,rel,MODELS[v][2]))
        print(v,'probe batch',i//B+1,flush=True)
    require(runner.weights_fingerprint(m)==spec['fingerprint'],'restore')
    frozen()
    save(receipt(v),dict(rows=rows,direction=digest(u.tolist()),columns=selected))

def verify_prediction():
    f=get('forecast')
    require(f['sources']==source_hashes() and f['features']==feature_hashes(),'forecast dependencies')
    return sha(path('forecast'))

@torch.no_grad()
def generate(v):
    # Hard barrier before loading any target for free generation.
    if v in TARGET:anchor=verify_prediction()
    else:anchor=None
    prior=get(receipt(v))
    m,t,b,w,items,u,spec=ready(v)
    require(prior['direction']==digest(u.tolist()),'direction')
    stops=MODELS[v][2]
    for j,a in enumerate(GRID):
        key=cell(v,a)
        if path(key+'.seal').exists():
            require(get(key)['forecast']==anchor and get(key)['features']==sha(path(receipt(v))),'stale')
            continue
        require(not path(key).exists(),'partial file')
        out=[]
        with edit(w,u,a) as (cols,rel):
            require(cols==prior['columns'] and abs(rel-prior['rows'][j][0]['relative'])<1e-8,'selection')
            for i in range(0,len(items),B):
                enc=pad(t,[x['prompt'] for x in items[i:i+B]])
                for row in R.decode(m,enc,eos=stops,cap=128):
                    ids=row['ids']
                    require(not set(ids).intersection(stops) and
                            ((row['end'] in stops and len(ids)<128) or (row['end'] is None and len(ids)==128)),'end')
                    text=t.decode(ids,skip_special_tokens=True,clean_up_tokenization_spaces=False)
                    out.append(dict(ids=ids,end=row['end'],text=text,loop=loop(text)))
                print(key,i//B+1,'/',len(items)//B,flush=True)
        require(len(out)==3*N and runner.weights_fingerprint(m)==spec['fingerprint'],'generation')
        frozen()
        save(key,dict(forecast=anchor,features=sha(path(receipt(v))),rows=out))

def feature_hashes():
    for v in MODELS:get(receipt(v))
    return {v:sha(path(receipt(v))) for v in MODELS}

def source_hashes():
    return {cell(v,a):sha(path(cell(v,a))) for v in SOURCE for a in GRID}

def curves(v,anchor):
    out=[]
    for a in GRID:
        d=get(cell(v,a))
        require(d['features']==sha(path(receipt(v))) and d['forecast']==anchor and len(d['rows'])==3*N,'cell')
        require(all(loop(x['text'])==x['loop'] for x in d['rows']),'loop')
        out.append(d['rows'])
    return out

def design(rows,keys):
    x=np.array([[[r[k] for k in keys] for r in batch] for batch in rows],dtype=float)
    require(x.shape==(len(GRID),3*N,len(keys)) and np.isfinite(x).all(),'design')
    return x

def fit(x,y,weights):
    from scipy.special import expit
    from scipy.optimize import minimize
    weights=weights/weights.sum()
    mu=weights@x
    sd=np.sqrt(weights@((x-mu)**2))
    sd[sd<1e-10]=1
    a=np.column_stack([np.ones(len(x)),(x-mu)/sd])
    def obj(b):
        t=a@b
        return (weights@(np.logaddexp(0,t)-y*t)+.005*(b@b),
                a.T@(weights*(expit(t)-y))+.01*b)
    res=minimize(obj,np.zeros(a.shape[1]),method='L-BFGS-B',jac=True,
                 options=dict(maxiter=1000,gtol=1e-10,ftol=1e-13))
    require(res.success and np.isfinite(res.x).all(),'fit failed')
    return dict(mu=mu.tolist(),sd=sd.tolist(),coef=res.x.tolist())

def predict(f,x):
    from scipy.special import expit
    b=np.array(f['coef'])
    return expit(b[0]+((x-f['mu'])/f['sd'])@b[1:])

def train(features,labels):
    require(set(labels)==set(SOURCE) and set(features)==set(MODELS),'split')
    y=np.concatenate([labels[v].reshape(-1) for v in SOURCE])
    require(len(y)==len(SOURCE)*len(GRID)*3*N and np.isin(y,[0,1]).all(),'labels')
    weights=np.repeat([.25,.25,.50],len(y)//3)
    out={}
    for name,keys in SETS.items():
        data={v:design(features[v],keys) for v in MODELS}
        x=np.concatenate([data[v].reshape(-1,len(keys)) for v in SOURCE])
        fitted=fit(x,y,weights)
        out[name]=dict(keys=keys,fit=fitted,
             predictions={v:predict(fitted,data[v]).tolist() for v in TARGET})
    return out

def forecast():
    require(not any(path(cell(v,a)).exists() or path(cell(v,a)+'.seal').exists()
                    for v in TARGET for a in GRID),'late forecast')
    features={v:get(receipt(v))['rows'] for v in MODELS}
    y={v:np.array([[int(x['loop']) for x in group] for group in curves(v,None)]) for v in SOURCE}
    predictions=train(features,y)
    save('forecast',dict(features=feature_hashes(),sources=source_hashes(),models=predictions,grid=list(GRID)))
    print('Sealed forecast SHA256',verify_prediction(),flush=True)

def onset(curve,level=.10):
    return next((a for a,p in zip(GRID,curve,strict=True) if p>=level),None)

def evaluate(preds,y):
    # Errors are averaged across prompts BEFORE squaring. Bootstrap prompt triples together.
    require(y.shape==(len(TARGET),len(GRID),3*N),'test shape')
    rng=np.random.default_rng(0)
    wt=rng.multinomial(N,np.full(N,1/N),size=10000)/N
    results={}
    draws={}
    for name,p in preds.items():
        require(p.shape==y.shape and np.isfinite(p).all() and ((p>=0)&(p<=1)).all(),'predictions')
        err=(p-y).reshape(len(TARGET),len(GRID),N,3).mean(-1)
        sq=err.mean(-1)**2
        draws[name]=((wt@err.reshape(-1,N).T)**2).mean(-1)
        results[name]=dict(mse=float(sq.mean()),family_mse=sq.mean(-1).tolist(),
            curves=p.mean(-1).tolist(),onset=[onset(row) for row in p.mean(-1)],
            severe=[onset(row,.5) for row in p.mean(-1)],brier=float(((p-y)**2).mean()))
    def comparison(k,l):
        delta=results[k]['mse']-results[l]['mse']
        effects=np.array(results[k]['family_mse'])-results[l]['family_mse']
        ci=np.percentile(draws[k]-draws[l],[2.5,97.5])
        return dict(delta=delta,family_delta=effects.tolist(),ci=ci.tolist(),
                    positive_both=bool((effects>0).all()),pooled_positive=bool(ci[0]>0 and delta>0))
    primary=comparison('G','GE')
    return dict(models=list(TARGET),grid=list(GRID),rates=y.mean(-1).tolist(),
        onset=[onset(row) for row in y.mean(-1)],severe=[onset(row,.5) for row in y.mean(-1)],
        primary=primary,criterion_met=primary['positive_both'] and primary['pooled_positive'],
        descriptive_generic=comparison('GD','GDE'),predictors=results)

def score():
    anchor=verify_prediction()
    test={v:curves(v,anchor) for v in TARGET}
    y=np.array([[[int(x['loop']) for x in group] for group in test[v]] for v in TARGET])
    forecast_models=get('forecast')['models']
    preds={k:np.array([z['predictions'][v] for v in TARGET]) for k,z in forecast_models.items()}
    require(set(preds)==set(SETS),'predictors')
    result=evaluate(preds,y)
    result['forecast']=anchor
    result['test_cells']={cell(v,a):sha(path(cell(v,a))) for v in TARGET for a in GRID}
    result['descriptive']={}
    for v in MODELS:
        rows=test[v] if v in TARGET else curves(v,None)
        result['descriptive'][v]=[dict(alpha=a,loops=sum(x['loop'] for x in g),
            cap=sum(x['end'] is None for x in g),empty=sum(not x['text'].strip() for x in g),
            mean_length=float(np.mean([len(x['ids']) for x in g]))) for a,g in zip(GRID,rows,strict=True)]
    save('results',result)

def main(cmd,v):
    require((v in MODELS)==(cmd in ('check','probe','generate')),'model argument')
    if cmd=='check':
        require(check(v)==read(MAN)['models'][v],'manifest')
        return
    head=frozen()
    require(read(MAN)['panels']=={s:digest(panel(s)) for s in ('fit','test','direction')},'panel')
    if cmd=='init':
        RUN.mkdir(parents=True)
        write(path('start'),dict(commit=head,manifest=sha(MAN),utc=utc()))
        return
    start=read(path('start'))
    require(head==start['commit'] and sha(MAN)==start['manifest'],'start')
    if cmd=='probe':return probe(v)
    if cmd=='generate':return generate(v)
    if cmd=='forecast':return forecast()
    if cmd=='score':return score()
    raise ValueError(cmd)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('cmd',choices=['check','init','probe','generate','forecast','score'])
    p.add_argument('model',nargs='?',choices=tuple(MODELS))
    args=p.parse_args()
    main(args.cmd,args.model)
