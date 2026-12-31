"""SmolLM2 transfer of first_v1. The check command uses only synthetic inference."""
import argparse, csv, json, secrets, hashlib
from types import SimpleNamespace
from datetime import datetime, timezone
import first_v1 as F
from first_v1 import C,R,L,runner,torch,np,gstats,ROOT,require,git,read,write,sha,panel,views,sheet,ratings,FIELDS,ARMS
from judge import GroundTruthChecker
import pipeline, provenance

RUN=ROOT/'runs/smol_first_v1'
NAME='HuggingFaceTB/SmolLM2-360M-Instruct'
REV='a10cc1512eabd3dde888204e902eca88bddb4951'
MODELS=('smol360',)
STOP=(2,0)
MAN=ROOT/'smol_first_v1_inputs.json'
KW=dict(revision=REV,local_files_only=True,trust_remote_code=False)

def frozen():
    h=git('rev-parse','HEAD')
    require(h==git('rev-parse','refs/tags/prereg/smol_first_v1^{commit}')
            and git('rev-parse','HEAD^')=='2b3fe84d93ae85e57e09341093cdaee83bcae0b6'
            and not git('status','--porcelain'),'registration')
    return h

def prompt(tok,e):
    return pipeline.build_prompt(tok,e['question'],e['context'])

def inputs(tok,ex):
    return [dict(item=e['id'],ids=tok(prompt(tok,e))['input_ids']) for e in ex]

def load():
    from transformers import AutoTokenizer,AutoModelForCausalLM
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    require(torch.xpu.is_available() and torch.xpu.get_device_name(0)==L.CFG['gpu'],'XPU')
    require(provenance.dependency_versions()==L.CFG['versions'],'versions')
    tok=AutoTokenizer.from_pretrained(NAME,**KW)
    tok.padding_side='left'
    require((tok.eos_token_id,tok.convert_tokens_to_ids('<|endoftext|>'))==STOP
            and tok.pad_token_id==2 and tok.convert_tokens_to_ids('<|im_end|>')==2,'stop')
    model=AutoModelForCausalLM.from_pretrained(NAME,**KW,dtype=torch.float32,attn_implementation='eager').eval().to('xpu')
    require(len(model.model.layers)==32 and tuple(model.model.layers[31].mlp.down_proj.weight.shape)==(960,2560),'shape')
    require(all(x.device.type=='xpu' and x.dtype==torch.float32 for x in model.parameters()),'placement')
    return model,tok

def manifest(model,tok):
    return dict(model=NAME,revision=REV,stop=list(STOP),fp=runner.weights_fingerprint(model),
                diagnose=inputs(tok,C.diagnose_inputs()),evaluate=inputs(tok,panel()),
                gpu=torch.xpu.get_device_name(0),versions=provenance.dependency_versions())

@torch.no_grad()
def collect(model,tok,ex,rows,cap=128):
    buckets={'grounded':[],'hallucinated':[]}
    audit=[]
    for start in range(0,len(ex),8):
        batch=ex[start:start+8]
        prompts=[pipeline.build_prompt(tok,e['question'],e['context']) for e in batch]
        enc=R.encode(tok,prompts)
        outputs=R.decode(model,enc,cap=cap,eos=STOP)
        for j,(e,out) in enumerate(zip(batch,outputs,strict=True)):
            prompt=rows[start+j]['ids']
            require(enc.input_ids[j][enc.attention_mask[j].bool()].tolist()==prompt,'diagnostic prompt')
            text=tok.decode(out['ids'],skip_special_tokens=True)
            ok=GroundTruthChecker.check_v2(SimpleNamespace(**e),text)['correct_behavior']
            # Preserve the exact generated token boundary even for leading whitespace.
            ids=prompt+out['ids']
            size=min(32,len(ids)-len(prompt))
            if size:
                x=torch.tensor([ids],device='xpu')
                h=model(input_ids=x,attention_mask=torch.ones_like(x),output_hidden_states=True,
                        logits_to_keep=1,use_cache=False).hidden_states
                require(len(h)==33,'hidden states')
                means=torch.stack([a[0,-size:].mean(0) for a in h[1:]])
            else:
                means=torch.zeros((32,960),device='xpu')
            buckets['grounded' if ok else 'hallucinated'].append(means)
            audit.append(dict(item=e['id'],ids=out['ids'],checker=bool(ok)))
    return buckets,audit

def direction(buckets):
    u,gap=pipeline.contrast_direction(buckets,min_per_bucket=5,return_gap=True)
    require(bool(torch.isfinite(u).all()) and gap[31].item()>1e-8,'direction')
    return u

def intervene(edit,u,alpha):
    spec=pipeline.apply_edit(edit,u,[31],alpha=alpha,k=64)
    cols=spec['layers'][31]
    require(len(set(cols))==64 and all(0<=j<2560 for j in cols),'columns')
    return cols



def toy():
    return [dict(id=str(i),question='What color is the '+obj+'?',context='The '+obj+' is green.',
                 gold_answer='green',distractor_answer='red',context_entails_answer=True)
            for i,obj in enumerate(['flag','little box','big toy boat','key','hat','door','kite','cup'])]

def verify(model,tok,u,fp):
    enc=R.encode(tok,[prompt(tok,e) for e in toy()])
    ref=R.decode(model,enc,cap=8,eos=STOP)
    with runner.edit_session(model,[31]):
        cols=intervene(model,u,0)
        require(runner.weights_fingerprint(model)==fp and ref==R.decode(model,enc,cap=8,eos=STOP),'zero')
    with runner.edit_session(model,[31]):
        require(cols==intervene(model,u,8) and runner.weights_fingerprint(model)!=fp,'edit')
        for a in R.decode(model,enc,cap=8,eos=STOP): views(tok,a['ids'])
    require(runner.weights_fingerprint(model)==fp,'restore')
    return cols

def check(model,tok,m):
    b,_=collect(model,tok,toy(),inputs(tok,toy()),cap=8)
    h=b['grounded']+b['hallucinated']
    require(len(h)==8 and all(x.shape==(32,960) and torch.isfinite(x).all() for x in h),'hidden')
    u=torch.zeros((32,960),device='xpu')
    u[31,0]=1
    verify(model,tok,u,m['fp'])
    print('Synthetic XPU batch, hidden states, zero, edit and restoration passed',m['fp'],flush=True)

def generate(model,tok,m,head):
    ex=panel()
    RUN.mkdir(parents=True)
    write(RUN/'start.json',dict(commit=head,manifest=sha(MAN),utc=datetime.now(timezone.utc).isoformat()))
    b,audit=collect(model,tok,C.diagnose_inputs(),m['diagnose'])
    write(RUN/'diagnose.json',audit)
    u=direction(b)
    with (RUN/'direction.pt').open('xb') as f:torch.save(u.cpu(),f)
    cols=verify(model,tok,u,m['fp'])
    write(RUN/'selection.json',dict(columns=cols,layer=31,k=64,alpha=8))
    rows=[{} for e in ex]
    def run(arm):
        for j in range(0,len(ex),8):
            enc=R.encode(tok,[prompt(tok,e) for e in ex[j:j+8]])
            for i in range(8):
                require(enc.input_ids[i][enc.attention_mask[i].bool()].tolist()==m['evaluate'][j+i]['ids'],'prompt')
            for i,a in enumerate(R.decode(model,enc,cap=128,eos=STOP),j):
                rows[i][arm+'_raw']=a
                for view,x in views(tok,a['ids']).items(): rows[i][arm+'_'+view]=x
            print(arm,j//8+1,'/54',flush=True)
    run('base')
    with runner.edit_session(model,[31]):
        require(cols==intervene(model,u,8) and runner.weights_fingerprint(model)!=m['fp'],'edit')
        run('edit')
    require(runner.weights_fingerprint(model)==m['fp'] and frozen()==head,'restore')
    require(all(all(k in x for k in ARMS) for x in rows),'incomplete')
    write(RUN/'smol360.json',rows)
    write(RUN/'smol360.seal.json',seal(head))

def seal(head):
    return dict(commit=head,manifest=sha(MAN),files={n:sha(RUN/n) for n in
        ('start.json','diagnose.json','direction.pt','selection.json','smol360.json')})

def analyze(ex,data,lab):
    facts=[e['fact_id'] for e in ex]
    groups=sorted({e['condition'] for e in ex})
    out={}
    tests=[]
    for v in MODELS:
        rows=data[v]
        report={}
        for j,label in enumerate(['core','ok']):
            scores={k:np.array([lab[i,row[k]['text']][j] for i,row in enumerate(rows)],float) for k in ARMS}
            arms={}
            for k,a in scores.items():
                n=np.array([row[k]['tokens'] for row in rows])
                arms[k]=dict(correct=int(a.sum()),accuracy=float(a.mean()),tokens=float(n.mean()),empty=int(sum(n==0)),
                             by_condition={g:float(a[[e['condition']==g for e in ex]].mean()) for g in groups})
            b,f,e,t=[scores[k] for k in ARMS]
            effects={}
            for name,x,y in [('first_edit',f,t),('full_edit',b,e),('base_cut',b,f),('edit_cut',e,t),
                             ('interaction',e-b,t-f)]:
                d=L.summarize(x,y,facts)
                d['left_mean']=d.pop('base')
                d['right_mean']=d.pop('winner')
                if name!='interaction':d.update(gains=int(sum(y>x)),losses=int(sum(y<x)))
                if label=='ok' and name in ('first_edit','base_cut','interaction'):tests.append(d)
                effects[name]=d
            report[label]=dict(arms=arms,effects=effects)
        report['additional_failure_counts']={k:report['core']['arms'][k]['correct']-report['ok']['arms'][k]['correct'] for k in ARMS}
        out[v]=report
    require(len(tests)==3,'family')
    for d,p in zip(tests,gstats.holm([d['p_sign_flip'] for d in tests])):
        d.update(holm=p,decision=('positive' if d['effect']>0 else 'negative') if p<=.05 and d['effect'] else 'inconclusive')
    return dict(models=out)

def review(cmd,ex,head,data):
    unique=sorted({(i,row[k]['text']) for rows in data.values() for i,row in enumerate(rows) for k in ARMS})
    path=RUN/'keys.json'
    form=RUN/'review.csv'
    meta=RUN/'export.json'
    stages={v:sha(RUN/(v+'.seal.json')) for v in MODELS}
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
    results=analyze(ex,data,dict(zip(keys,decisions)))
    write(RUN/'results.json',dict(commit=head,lock=sha(RUN/'locked.json'),results=results))



def main(cmd):
    if cmd in ('check','generate'):
        if cmd=='generate':
            head=frozen()
            require(not RUN.exists(),'run exists')
        model,tok=load()
        m=manifest(model,tok)
        require(m==read(MAN),'manifest')
        if cmd=='check':return check(model,tok,m)
        return generate(model,tok,m,head)
    head=frozen()
    require(read(RUN/'smol360.seal.json')==seal(head),'seal')
    ex=panel()
    rows=read(RUN/'smol360.json')
    require(len(rows)==len(ex),'size')
    review(cmd,ex,head,{'smol360':rows})

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('cmd',choices=['check','generate','export','compare','lock','score'])
    main(ap.parse_args().cmd)
