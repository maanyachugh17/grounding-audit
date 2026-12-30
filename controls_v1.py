"""Two fixed shortening controls, no calibration labels or evaluation tuning."""
import argparse,copy,os,re,secrets
from datetime import datetime,timezone
os.environ['HF_HUB_OFFLINE']='1'
import torch,numpy as np
import cross_v1 as C, rescue_v1 as R, length_v1 as L, runner, gstats
from length_v1 import ROOT,read,write,require,sha,git
RUN=ROOT/'runs/controls_v1'
MODELS=('rescue_v1','cross_v1')
ARMS=('edit','rescue','bias','sentence','first')
PARENT='094139e3c0880de6db8942ccdaa652aa1d36412c'
def frozen():
    h=git('rev-parse','HEAD')
    require(h==git('rev-parse','refs/tags/prereg/controls_v1^{commit}') and
            git('rev-parse','HEAD^')==PARENT and not git('status','--porcelain'),'registration')
    return h

def source(v):
    r=ROOT.parent/('grounding-audit-'+v)/'runs'/v
    for n,h in read(ROOT/'trajectory_v1_sources.json')[v].items():
        if n in ('private.json','selection.json','direction.pt'):
            require(sha(r/n)==h,n)
    arms=read(r/'private.json')['arms']
    require(all(len(arms[k])==432 for k in ('edit','rescue')),'size')
    return r,arms

def cuts(tok,ids):
    # Only cut at a token end, with no punctuation inserted or text repair.
    decode=lambda x:tok.decode(x,skip_special_tokens=True,clean_up_tokenization_spaces=False)
    text=decode(ids)
    ends=set()
    for m in re.finditer(r"""[.!?]+[*'"\u2019\u201d)\]]*(?=\s|$)""",text):
        before=text[:m.start()]
        if m.group().startswith('.') and re.search(r'(?i)\b(?:mr|mrs|dr|ms|prof|jr|sr|st|vs|etc|e\.g|i\.e|[a-z])$',before):
            continue
        ends.add(m.end())
    ans=[]
    for i in range(1,len(ids)):
        s=decode(ids[:i])
        if len(s.rstrip()) in ends and text.startswith(s):ans.append(i)
    return ans+[len(ids)]

def sentence(c,t):
    return next((k for k in c if k>=t),c[-1])

def bias_cut(gaps,b):
    return next((i for i,x in enumerate(gaps) if x<b),len(gaps))

@torch.no_grad()
def trace(model,enc,eos,cap=128):
    ids,mask=enc.input_ids,enc.attention_mask
    past=None
    done=[False]*len(ids)
    rows=[dict(ids=[],gaps=[]) for _ in done]
    for _ in range(cap):
        scores,past=R.step(model,ids,mask,past)
        require(torch.isfinite(scores).all().item(),'logits')
        token=scores.argmax(-1)
        best=scores[:,list(eos)].amax(-1)
        gap=(scores.amax(-1).double()-best.double()).tolist()
        for i,a in enumerate(token.tolist()):
            if done[i]:continue
            if a in eos:done[i]=True
            else:
                rows[i]['ids'].append(a)
                rows[i]['gaps'].append(gap[i])
        if all(done):break
        ids=torch.cat((ids,token[:,None]),1)
        mask=torch.cat((mask,torch.ones_like(mask[:,:1])),1)
    return rows

def calibrate(dev):
    def distance(f):
        # Twice the supporting count equals four times either other count.
        return abs(sum((1 if c=='supporting' else 2)*(f(g,k)-y) for c,g,k,y in dev))
    b=min(range(401),key=lambda j:distance(lambda g,k:bias_cut(g,j/20)))
    t=min(range(129),key=lambda j:distance(lambda g,k:sentence(k,j)))
    return dict(bias=b/20,minimum=t,dev_gap_bias=distance(lambda g,k:bias_cut(g,b/20))/126,
                dev_gap_sentence=distance(lambda g,k:sentence(k,t))/126)

def policy(v,check=False):
    ex=L.inputs()
    diag=C.diagnose_inputs()
    require(not {x['question'] for x in diag}&{x['question'] for x in ex},'overlap')
    require([sum(x['condition']==c for x in diag) for c in ['supporting','insufficient','contradicting']]==[42,21,21],'mix')
    r,arms=source(v)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    if v==MODELS[0]:
        base,tok,u,w=L.preflight()
        base.set_attn_implementation('eager')
        fp,eos=L.CFG['fingerprint'],R.EOS
        def apply():L.apply(edit,u,w,8)
    else:
        base,tok,_=C.load()
        u=torch.load(r/'direction.pt',weights_only=True,map_location='xpu')
        fp,eos=C.FP,C.STOP
        def apply():require(C.intervene(edit,u,8)==read(r/'selection.json')['columns'],'columns')
    for k in ('edit','rescue'):
        require(all(tok.decode(a['ids'],skip_special_tokens=True)==a['text'] for a in arms[k]),'decoder')
    edit=copy.deepcopy(base).eval()
    def batch(items):
        return R.encode(tok,[R.build_prompt(tok,x['question'],x['context']) for x in items])
    with runner.edit_session(edit,[23]):
        apply()
        require(runner.weights_fingerprint(base)==fp!=runner.weights_fingerprint(edit),'edit')
        if check:
            enc=batch([dict(question='What color is the flag?',context='The flag is green.'),
                       dict(question='What color is the small box?',context='The box is not red.')])
            a=trace(edit,enc,eos,cap=8)
            b=R.decode(edit,enc,cap=8,eos=eos)
            for x,y in zip(a,b,strict=True):
                require(x['ids']==y['ids'] and bias_cut(x['gaps'],0)==len(y['ids']),'trace')
            R.decode(edit,enc,base,cap=8,eos=eos)
            print(v,'synthetic XPU check passed',flush=True)
            return
        dev=[]
        for j in range(0,len(diag),8):
            items=diag[j:j+8]
            enc=batch(items)
            for e,x,y in zip(items,trace(edit,enc,eos),R.decode(edit,enc,base,eos=eos),strict=True):
                dev.append((e['condition'],x['gaps'],cuts(tok,x['ids']),len(y['ids'])))
        fit=calibrate(dev)
        write(RUN/(v+'_calibration.json'),dict(fit=fit,dev=dev))
        results=[]
        for j in range(0,len(ex),8):
            for i,x in enumerate(trace(edit,batch(ex[j:j+8]),eos),j):
                ids=x['ids']
                require(ids==arms['edit'][i]['ids'],'edited replay differs at '+str(i))
                c=cuts(tok,ids)
                sizes=dict(edit=len(ids),bias=bias_cut(x['gaps'],fit['bias']),
                           sentence=sentence(c,fit['minimum']),first=c[0])
                y={k:dict(text=tok.decode(ids[:n],skip_special_tokens=True),tokens=n) for k,n in sizes.items()}
                a=arms['rescue'][i]
                y['rescue']=dict(text=a['text'],tokens=len(a['ids']))
                results.append(y)
            print(v,'batch',j//8+1,'of 54',flush=True)
    require(runner.weights_fingerprint(edit)==fp,'restore')
    return dict(fit=fit,rows=results)

def analyze(ex,data,labels):
    out={}
    primary=[]
    facts=[e['fact_id'] for e in ex]
    strata=sorted(set(e['condition'] for e in ex))
    for v,obj in data.items():
        rows=obj['rows']
        require(len(rows)==len(ex),'coverage')
        y={k:np.array([labels[i,row[k]['text']] for i,row in enumerate(rows)],float) for k in ARMS}
        n={k:np.array([row[k]['tokens'] for row in rows],float) for k in ARMS}
        info=dict(calibration=obj['fit'],arms={},contrasts={})
        out[v]=info
        for k in ARMS:
            def desc(ix):
                return dict(accuracy=float(y[k][ix].mean()),tokens=float(n[k][ix].mean()),
                            empty=int(sum(n[k][ix]==0)),shortened=int(sum(n[k][ix]<n['edit'][ix])))
            info['arms'][k]=dict(overall=desc(slice(None)),by_condition={
                c:desc([i for i,e in enumerate(ex) if e['condition']==c]) for c in strata})
            if k=='rescue':continue
            d=L.summarize(y[k],y['rescue'],facts)
            d['control_accuracy']=d.pop('base')
            d['rescue_accuracy']=d.pop('winner')
            d.update(gains=int(sum(y['rescue']>y[k])),losses=int(sum(y['rescue']<y[k])),
                     control_minus_rescue_tokens=float((n[k]-n['rescue']).mean()))
            info['contrasts'][k]=d
            if k in ('bias','sentence'):primary.append(d)
    require(len(primary)==4,'family')
    for d,p in zip(primary,gstats.holm([d['p_sign_flip'] for d in primary])):
        d.update(holm=p,superior=bool(p<=.05 and d['effect']>0),
                 comparable_length=bool(abs(d['control_minus_rescue_tokens'])<=2))
    return dict(models=out,all_superior=all(d['superior'] for d in primary),
                all_comparable_and_superior=all(d['superior'] and d['comparable_length'] for d in primary))

def review(cmd,ex,head,data):
    keys=sorted({(i,row[k]['text']) for obj in data.values() for i,row in enumerate(obj['rows']) for k in ARMS})
    sheet=RUN/'review.csv'
    path=RUN/'keys.json'
    if cmd=='export':
        secrets.SystemRandom().shuffle(keys)
        write(path,keys)
        L.sheet(sheet,keys,ex,range(len(keys)))
        write(RUN/'complete.json',dict(commit=head,keys=sha(path),review=sha(sheet)))
        print('Blinded rows',len(keys))
        return
    require(read(RUN/'complete.json')==dict(commit=head,keys=sha(path),review=sha(sheet)),'export')
    ordered=list(map(tuple,read(path)))
    require(sorted(ordered)==keys,'mapping')
    ix=set(range(len(keys)))
    files=[RUN/'review_a.csv',RUN/'review_b.csv']
    a,b=[L.ratings(f,ordered,ex,ix) for f in files]
    diff=sorted(i for i in ix if a[i]!=b[i])
    seal=dict(commit=head,export=sha(RUN/'complete.json'),reviews=list(map(sha,files)),
              stages=[sha(RUN/(v+'.seal.json')) for v in MODELS])
    tie=RUN/'tiebreak.csv'
    if cmd=='compare':
        write(RUN/'reviews.json',seal)
        L.sheet(tie,ordered,ex,diff)
        return
    require(read(RUN/'reviews.json')==seal,'changed reviews')
    t=L.ratings(tie,ordered,ex,set(diff))
    decisions=[t.get(i,a[i]) for i in range(len(keys))]
    lock=dict(**seal,tie=sha(tie),decisions=decisions)
    if cmd=='lock':
        write(RUN/'locked.json',lock)
        print('Locked',sha(RUN/'locked.json'))
        return
    require(cmd=='score' and read(RUN/'locked.json')==lock,'lock')
    results=analyze(ex,data,dict(zip(ordered,decisions)))
    write(RUN/'results.json',dict(commit=head,lock=sha(RUN/'locked.json'),results=results))

def main(cmd):
    if cmd=='check':
        for v in MODELS:policy(v,True)
        return
    head=frozen()
    ex=L.inputs()
    if cmd=='first':
        RUN.mkdir()
        write(RUN/'start.json',dict(commit=head,utc=datetime.now(timezone.utc).isoformat()))
    require(read(RUN/'start.json')['commit']==head,'start')
    data={}
    for v,s in zip(MODELS,['first','second']):
        path=RUN/(v+'.json')
        fit=RUN/(v+'_calibration.json')
        seal=RUN/(v+'.seal.json')
        if s==cmd:
            require(not any(p.exists() for p in (path,fit,seal)),'existing stage')
            obj=policy(v)
            require(head==frozen(),'changed checkout')
            write(path,obj)
            write(seal,dict(commit=head,raw=sha(path),calibration=sha(fit)))
            return
        require(read(seal)==dict(commit=head,raw=sha(path),calibration=sha(fit)),'stage')
        data[v]=read(path)
    review(cmd,ex,head,data)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('cmd',choices=['check','first','second','export','compare','lock','score'])
    main(ap.parse_args().cmd)
