"""Prospective strength study. check only forwards toy inputs."""
import os
os.environ['HF_HUB_OFFLINE']='1'
import argparse, secrets, csv, re, collections, hashlib, json
from datetime import datetime,timezone
import smol_first_v1 as S
from smol_first_v1 import (C,R,L,runner,torch,np,gstats,ROOT,require,git,read,write,sha,
                           panel,sheet,ratings,FIELDS)
import trajectory_v1 as T
import eos_v1 as E
MODELS=('qwen25','qwen35','smol360')
GRID=(0,0.5,1,2,4,6,8)
NEW=GRID[1:-1]
RUN=ROOT/'runs/strength_v1'
MAN=ROOT/'strength_v1_inputs.json'
PARENT='f9adb6cef8c8ba749dbf222bca9c8034fdcd6a52'
def utc():return datetime.now(timezone.utc).isoformat()
def frozen():
    h=git('rev-parse','HEAD')
    require(h==git('rev-parse','refs/tags/prereg/strength_v1^{commit}') and
            git('rev-parse','HEAD^')==PARENT and not git('status','--porcelain'),'registration')
    return h

def folder(name):return ROOT.parent/('grounding-audit-'+name)/'runs'/name

def sources():
    out={}
    for n,files in [('cross_v1',['direction.pt','selection.json']),
                    ('smol_first_v1',['direction.pt','selection.json','smol360.json','smol360.seal.json']),
                    ('first_v1',['qwen25.json','qwen25.seal.json','qwen35.json','qwen35.seal.json'])]:
        out[n]={f:sha(folder(n)/f) for f in files}
    for f,h in out['cross_v1'].items():
        require(h==read(ROOT/'trajectory_v1_sources.json')['cross_v1'][f],f)
    for v in MODELS:
        sm=v=='smol360'
        n='smol_first_v1' if sm else 'first_v1'
        seal=read(folder(n)/(v+'.seal.json'))
        require(seal['commit']==(PARENT if sm else '2b3fe84d93ae85e57e09341093cdaee83bcae0b6'),'parent seal')
        for f,h in out[n].items():
            if f.endswith('.seal.json') or (not sm and f!=v+'.json'):continue
            require(h==(seal['files'][f] if sm else seal['raw']),f)
    return out

def load(v):
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    if v=='qwen25':
        model,tok,u,w=L.preflight()
        model.set_attn_implementation('eager')
        fp,eos,level=L.CFG['fingerprint'],R.EOS,23
        def apply(a):L.apply(model,u,w,a)
    else:
        if v=='qwen35':
            model,tok,_=C.load()
            fp,eos,level,fn,n=C.FP,C.STOP,23,C.intervene,'cross_v1'
        else:
            model,tok=S.load()
            require(S.manifest(model,tok)==read(S.MAN),'smol inputs')
            fp,eos,level,fn,n=read(S.MAN)['fp'],S.STOP,31,S.intervene,'smol_first_v1'
        u=torch.load(folder(n)/'direction.pt',map_location='xpu',weights_only=True)
        cols=read(folder(n)/'selection.json')['columns']
        def apply(a):require(fn(model,u,a)==cols,'columns')
    return model,tok,fp,eos,level,apply

def prepare(v,tok,ex):
    src=folder('smol_first_v1' if v=='smol360' else 'first_v1')
    rows=read(src/(v+'.json'))
    ids=[]
    for e,x in zip(ex,rows,strict=True):
        prompt=S.prompt(tok,e)
        p=tok(prompt)['input_ids']
        s=T.scripts(e)[0]
        a=tok.encode(s,add_special_tokens=False)
        require(a and tok(prompt+s)['input_ids']==p+a,'script boundary')
        for arm in ['base','edit']:
            seq=x[arm+'_raw']['ids']
            require(tok.decode(seq,skip_special_tokens=True)==x[arm+'_full']['text'],'decoding')
        ids.append(dict(prompt=p,natural=p+x['base_raw']['ids'],script=p+a))
    return rows,ids

def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def setup(v,check=False):
    ex=panel()
    require(sources()==read(MAN)['sources'],'sources')
    model,tok,fp,stop,level,apply=load(v)
    rows,ids=prepare(v,tok,ex)
    w=model.model.layers[level].mlp.down_proj.weight
    require(runner.weights_fingerprint(model)==fp,'weights')
    spec=dict(inputs=digest(ids),fp=fp,stop=list(stop),layer=level)
    if not check:require(read(MAN)['models'][v]==spec,'inputs')
    return model,tok,fp,stop,level,apply,rows,ids,w,spec

def metrics(model,ids,stop):
    x=torch.tensor([ids],device='xpu')
    z=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False,logits_to_keep=1).logits[0,-1]
    return E.metrics(z,ids,stop)

def relative(w,w0):
    x=w.detach().cpu().double()
    d=float((x-w0).norm()/w0.norm())
    require(np.isfinite(d),'ratio')
    return d

@torch.no_grad()
def check(v):
    model,tok,fp,stop,level,apply,_,_,w,spec=setup(v,True)
    enc=R.encode(tok,[S.prompt(tok,e) for e in S.toy()])
    toy=enc.input_ids[0][enc.attention_mask[0].bool()].tolist()
    ref=R.decode(model,enc,cap=5,eos=stop)
    w0=w.detach().cpu().double()
    for a in GRID:
        with runner.edit_session(model,[level]):
            apply(a)
            require((relative(w,w0)==0)==(a==0),'relative edit')
            metrics(model,toy,stop)
            if a in (0,2,8):
                result=R.decode(model,enc,cap=5,eos=stop)
                if not a:require(result==ref,'zero')
    require(runner.weights_fingerprint(model)==fp,'restore')
    print(v,'passed toy generation, all edit strengths, EOS and restoration',flush=True)
    return spec


def flags(text):
    w=re.findall(r'\w+',text.casefold())
    n=len(w)
    exact=any(w[i:i+p]*k==w[i:i+p*k] for p in range(1,n//3+1)
              for k in [max(3,(11+p)//p)] for i in range(n-p*k+1))
    grams=collections.Counter(zip(w,w[1:],w[2:],w[3:]))
    return exact,exact or max(grams.values(),default=0)>=4

def record(ids,end,text,stop):
    require(len(ids)<=128 and not set(ids).intersection(stop) and
        ((len(ids)==128 and end is None) or (len(ids)<128 and end in stop)),'termination')
    loop,broad=flags(text)
    return dict(ids=ids,end=end,text=text,loop=loop,broad=broad,cap=end is None,tokens=len(ids))

def init():
    head=frozen()
    require(sources()==read(MAN)['sources'],'inputs')
    panel()
    RUN.mkdir(parents=True)
    write(RUN/'start.json',dict(commit=head,manifest=sha(MAN),utc=utc()))

def save(name,data):
    p=RUN/(name+'.json')
    write(p,data)
    write(RUN/(name+'.seal.json'),dict(sha=sha(p),start=sha(RUN/'start.json'),utc=utc()))

def retrieve(name):
    p=RUN/(name+'.json')
    seal=read(RUN/(name+'.seal.json'))
    require(seal['start']==sha(RUN/'start.json') and seal['sha']==sha(p),name)
    return read(p)

@torch.no_grad()
def probe(v):
    require(not (RUN/(v+'.json')).exists(),'exists')
    model,tok,fp,stop,level,apply,rows,inputs,w,_=setup(v)
    w0=w.detach().cpu().double()
    anchors=[]
    for arm in ['base','edit']:
        anchors.append([record(x[arm+'_raw']['ids'],x[arm+'_raw']['end'],x[arm+'_full']['text'],stop) for x in rows])
    doses=[]
    for a in GRID:
        with runner.edit_session(model,[level]):
            apply(a)
            d=relative(w,w0)
            require((d==0)==(a==0),'magnitude')
            scores={k:[metrics(model,x[k],stop) for x in inputs] for k in ('natural','script')}
            doses.append(dict(alpha=a,relative=d,**scores))
        print(v,'probe complete',a,flush=True)
    require(runner.weights_fingerprint(model)==fp,'restore')
    frozen()
    save(v,dict(anchors=anchors,doses=doses))

def forecasts(endpoints,prob):
    # Inputs (...,2) and (...,7), same order for every checkpoint.
    t=np.asarray(GRID)/8
    base=prob[...,0:1]
    delta=base-prob[...,-1:]
    frac=np.clip((base-prob)/np.where(delta>=0.01,delta,1),0,1)
    lo= endpoints[...,0:1]
    diff=endpoints[...,1:2]-lo
    linear=lo+diff*t
    return linear,np.where(delta>=0.01,lo+diff*frac,linear)

def arrays(probes):
    y=np.array([[[x['loop'] for x in a] for a in p['anchors']] for p in probes],float)
    q=np.array([[[x['prob'] for x in d['natural']] for d in p['doses']] for p in probes])
    return y,q

def prediction(probes):
    y,q=arrays(probes)
    linear,eos=forecasts(y.mean(-1),q.mean(-1))
    return dict(grid=list(GRID),models=list(MODELS),linear=linear.tolist(),eos=eos.tolist(),
        probes=[sha(RUN/(v+'.json')) for v in MODELS])

def verify_forecast():
    pred=retrieve('forecast')
    require(pred==prediction([retrieve(v) for v in MODELS]),'prediction')
    return sha(RUN/'forecast.json')

def name(v,a):return v+'_a'+str(a)

def generate(v):
    forecast=verify_forecast()
    model,tok,fp,stop,level,apply,_,inputs,w,_=setup(v)
    w0=w.detach().cpu().double()
    probes=retrieve(v)
    ex=panel()
    for a in NEW:
        key=name(v,a)
        if (RUN/(key+'.seal.json')).exists():
            require(retrieve(key)['forecast']==forecast,'previous dose')
            continue
        require(not (RUN/(key+'.json')).exists(),'unsealed dose')
        output=[]
        with runner.edit_session(model,[level]):
            apply(a)
            require(abs(relative(w,w0)-probes['doses'][GRID.index(a)]['relative'])<1e-10,'changed dose')
            for j in range(0,len(ex),8):
                enc=R.encode(tok,[S.prompt(tok,e) for e in ex[j:j+8]])
                for i in range(8):
                    require(enc.input_ids[i][enc.attention_mask[i].bool()].tolist()==inputs[j+i]['prompt'],'tokens')
                for z in R.decode(model,enc,cap=128,eos=stop):
                    output.append(record(z['ids'],z['end'],tok.decode(z['ids'],skip_special_tokens=True),stop))
                print(key,j//8+1,'/54',flush=True)
        require(len(output)==432 and runner.weights_fingerprint(model)==fp,'restoration or count')
        frozen()
        save(key,dict(forecast=forecast,rows=output))

def gather():
    forecast=verify_forecast()
    probes=[retrieve(v) for v in MODELS]
    data={}
    for v,p in zip(MODELS,probes):
        data[v]={0:p['anchors'][0],8:p['anchors'][1]}
        for a in NEW:
            d=retrieve(name(v,a))
            require(d['forecast']==forecast and len(d['rows'])==432,'dose')
            data[v][a]=d['rows']
    return probes,data

def onset(curve,t=.10):
    return next((a for a,x in zip(GRID,curve,strict=True) if x>=t),None)

def gain(rates,probs):
    line,eos=forecasts(rates[...,[0,-1]],probs)
    return (((rates-line)**2-(rates-eos)**2)[...,1:-1]).mean(axis=(-2,-1))

def bootstrap(rates,probs,n=10000):
    # Joint fact resampling across all doses, checkpoints, and input conditions.
    rng=np.random.default_rng(0)
    m=rates.shape[-1]//3
    def clusters(x):return x.reshape(-1,m,3).mean(-1).T
    y,p=map(clusters,(rates,probs))
    counts=rng.multinomial(m,np.ones(m)/m,size=n)/m
    def draw(x):return (counts@x).reshape(n,*rates.shape[:2])
    b=draw(y)
    improvement=gain(b,draw(p))
    out=[]
    for j in range(len(MODELS)):
        out.append(dict(rate_ci=np.percentile(b[:,j],[2.5,97.5],axis=0).T.tolist(),
            first_crossing_counts=dict(collections.Counter(str(onset(row)) for row in b[:,j]))))
    return np.percentile(improvement,[2.5,97.5]).tolist(),out

def transfer(y,scale):
    pred=[]
    for i in range(len(y)):
        pred.append(np.mean([np.interp(scale[i,1:-1],scale[j],y[j])
                             for j in range(len(y)) if i!=j],axis=0))
    return dict(predicted=np.array(pred).tolist(),mae=np.abs(y[:,1:-1]-pred).mean(axis=1).tolist())

def analyze(ex,probes,data,lab):
    facts=[e['fact_id'] for e in ex]
    require(len(set(facts))==144 and all(len(set(facts[j:j+3]))==1 for j in range(0,432,3)),'fact triples')
    arr=np.array([[[x['loop'] for x in data[v][a]] for a in GRID] for v in MODELS],float)
    anchors,q=arrays(probes)
    require(np.array_equal(anchors,arr[:,[0,-1]]),'endpoints')
    y=arr.mean(-1)
    line,eos=forecasts(anchors.mean(-1),q.mean(-1))
    ci,boot=bootstrap(arr,q)
    delta=float(gain(y,q.mean(-1)))
    scale=np.array([[d['relative'] for d in p['doses']] for p in probes])
    require(np.all(np.diff(scale,axis=1)>0),'nonincreasing edit norm')
    pred=dict(mse_improvement=delta,ci=ci,criterion_met=ci[0]>0 and delta>0,
        linear_mse=float(np.mean((line[:,1:-1]-y[:,1:-1])**2)),
        eos_mse=float(np.mean((eos[:,1:-1]-y[:,1:-1])**2)))
    out=dict(grid=list(GRID),prediction=pred,models={},exploratory_transfer=dict(
        relative=transfer(y,scale),alpha=transfer(y,np.tile(GRID,(len(y),1)))))
    tests=[]
    for j,v in enumerate(MODELS):
        trend=L.summarize(arr[j,1:3].mean(0),arr[j,4:6].mean(0),facts)
        trend['low']=trend.pop('base')
        trend['high']=trend.pop('winner')
        tests.append(trend)
        model=dict(onset=onset(y[j]),severe=onset(y[j],.5),linear_onset=onset(line[j]),
            eos_onset=onset(eos[j]),linear=line[j].tolist(),eos=eos[j].tolist(),
            improvement=float(gain(y[j:j+1],q.mean(-1)[j:j+1])),bootstrap=boot[j],trend=trend,doses=[])
        for k,a in enumerate(GRID):
            rows=data[v][a]
            d=probes[j]['doses'][k]
            labels=np.array([lab[i,x['text']] for i,x in enumerate(rows)])
            result=dict(alpha=a,relative=d['relative'],loops=sum(x['loop'] for x in rows),
                broader=sum(x['broad'] for x in rows),cap=sum(x['cap'] for x in rows),
                stopped=sum(not x['cap'] for x in rows),mean_tokens=float(np.mean([x['tokens'] for x in rows])),
                empty=sum(not x['text'].strip() for x in rows),core=int(labels[:,0].sum()),ok=int(labels[:,1].sum()))
            for key in ('script','natural'):
                result[key]={metric:float(np.mean([x[metric] for x in d[key]])) for metric in d[key][0]}
            result['by_condition']={}
            for c in sorted(set(e['condition'] for e in ex)):
                ix=[i for i,e in enumerate(ex) if e['condition']==c]
                result['by_condition'][c]=dict(loops=sum(rows[i]['loop'] for i in ix),
                    cap=sum(rows[i]['cap'] for i in ix),core=int(labels[ix,0].sum()),ok=int(labels[ix,1].sum()))
            model['doses'].append(result)
        out['models'][v]=model
    for d,p in zip(tests,gstats.holm([x['p_sign_flip'] for x in tests])):
        d.update(holm=p,decision=('increase' if d['effect']>0 else 'decrease') if p<=.05 and d['effect'] else 'inconclusive')
    return out

def review(cmd,ex,head,data,probes):
    unique=sorted({(i,row['text']) for arms in data.values() for rows in arms.values() for i,row in enumerate(rows)})
    path=RUN/'keys.json'
    form=RUN/'review.csv'
    meta=RUN/'export.json'
    stages={v:sha(RUN/(v+'.seal.json')) for v in [*MODELS,'forecast']+[name(v,a) for v in MODELS for a in NEW]}
    if cmd=='export':
        secrets.SystemRandom().shuffle(unique)
        write(path,unique)
        sheet(form,unique,ex,range(len(unique)))
        write(meta,dict(commit=head,keys=sha(path),review=sha(form),stages=stages))
        print('Blinded answers',len(unique))
        return
    require(read(meta)==dict(commit=head,keys=sha(path),review=sha(form),stages=stages),'changed export')
    keys=list(map(tuple,read(path)))
    require(sorted(keys)==unique,'mapping')
    ix=set(range(len(keys)))
    files=[RUN/'review_a.csv',RUN/'review_b.csv']
    a,b=[ratings(p,keys,ex,ix) for p in files]
    diff=sorted(i for i in ix if a[i]!=b[i])
    tie=RUN/'tiebreak.csv'
    seal=dict(commit=head,export=sha(meta),reviews=list(map(sha,files)),blank_sheet=sha(tie) if cmd!='compare' else None)
    if cmd=='compare':
        sheet(tie,keys,ex,diff)
        seal['blank_sheet']=sha(tie)
        write(RUN/'reviews.json',seal)
        return
    require(read(RUN/'reviews.json')==seal,'changed reviews')
    t=ratings(RUN/'adjudicated.csv',keys,ex,set(diff))
    for i in diff:
        require(all(t[i][j] in (a[i][j],b[i][j]) for j in (0,1)),'changed agreed field')
    decisions=[t.get(i,a[i]) for i in range(len(keys))]
    lock=dict(**seal,blank=sha(tie),tie=sha(RUN/'adjudicated.csv'),decisions=decisions)
    if cmd=='lock':
        write(RUN/'locked.json',lock)
        print('Locked',sha(RUN/'locked.json'))
        return
    require(cmd=='score' and read(RUN/'locked.json')==lock,'lock')
    results=analyze(ex,probes,data,dict(zip(keys,decisions)))
    write(RUN/'results.json',dict(commit=head,lock=sha(RUN/'locked.json'),results=results))




def main(cmd,v=None):
    if cmd in ('check','probe','generate'):require(v in MODELS,'model')
    else:require(v is None,'unexpected model')
    if cmd=='check':
        require(check(v)==read(MAN)['models'][v],'model inputs')
        return
    if cmd=='init':return init()
    head=frozen()
    start=read(RUN/'start.json')
    require(start['commit']==head and start['manifest']==sha(MAN) and sources()==read(MAN)['sources'],'start')
    if cmd=='probe':return probe(v)
    if cmd=='forecast':
        require(not any((RUN/(name(k,a)+'.json')).exists() for k in MODELS for a in NEW),'late forecast')
        save('forecast',prediction([retrieve(k) for k in MODELS]))
        print('Forecast SHA256',sha(RUN/'forecast.json'))
        return
    if cmd=='generate':return generate(v)
    probes,data=gather()
    review(cmd,panel(),head,data,probes)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('cmd',choices=['check','init','probe','forecast','generate','export','compare','lock','score'])
    ap.add_argument('model',nargs='?',choices=MODELS)
    args=ap.parse_args()
    main(args.cmd,args.model)
