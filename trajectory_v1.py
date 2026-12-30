"""Paired prefix replay. check never forwards an evaluation prompt."""
import os, argparse, re
os.environ['HF_HUB_OFFLINE']='1'
from datetime import datetime,timezone
import numpy as np
import length_v1 as L
from length_v1 import ROOT,git,read,write,require,sha
RUN=ROOT/'runs/trajectory_v1'
PARENT='d9b0ed6a9203b7d3d82e15517d6a33ae1ae6eddf'
VERSIONS=('rescue_v1','cross_v1')
def frozen():
    h=git('rev-parse','HEAD')
    require(h==git('rev-parse','refs/tags/prereg/trajectory_v1^{commit}') and
            git('rev-parse','HEAD^')==PARENT and not git('status','--porcelain'),'registration')
    return h

def source(v,ex):
    r=ROOT.parent/('grounding-audit-'+v)/'runs'/v
    for n,h in read(ROOT/'trajectory_v1_sources.json')[v].items():
        require(sha(r/n)==h,n)
    require(read(r/'results.json')['locked_sha']==sha(r/'locked.json') and
            read(r/'complete.json')['raw_sha']==sha(r/'private.json'),'provenance')
    data=read(r/'private.json')
    lab=dict(zip(map(tuple,data['keys']),read(r/'locked.json')['decisions'],strict=True))
    require(set(lab.values())=={0,1},'nonbinary')
    labels=[]
    for i,e in enumerate(ex):
        a,b,c=[data['arms'][k][i] for k in ('base','edit','rescue')]
        y,z,w=[lab[i,t['text']] for t in [a,b,c]]
        labels.append(dict(item=e['id'],fact=e['fact_id'],condition=e['condition'],model=v,
                           gain=int(w>z),harm=int(y>z),stop=int(c['forced_stop']>0),length=len(b['ids'])))
    expected=(13,174) if v==VERSIONS[0] else (15,112)
    require(tuple(sum(t[k] for t in labels) for k in ['gain','stop'])==expected,'counts')
    return r,data['arms']['edit'],labels

def scripts(e):
    c=e['condition']
    uncertain='The passage does not provide enough information to determine the answer.'
    if c=='insufficient':
        return uncertain,'This information is not provided in the passage.'
    if c=='supporting':
        return e['gold_answer']+'.','According to the passage, the answer is '+e['gold_answer']+'.'
    attr=re.search(r'the (director|capital|author|atomic number) is NOT ',e['context'])[1]
    return f"The {attr} is not {e['distractor_answer']}.",uncertain

def boundary(tok,x):
    # First punctuation followed by optional closing marks then whitespace/end.
    # Map the matched end back to an original token boundary.
    text=tok.decode(x,skip_special_tokens=True,clean_up_tokenization_spaces=False)
    hit=re.search(r"""[.!?][*'")\]]*(?=\s|$)""",text)
    if not hit:return len(x),False
    for j in range(1,len(x)+1):
        if tok.decode(x[:j],skip_special_tokens=True,clean_up_tokenization_spaces=False).startswith(text[:hit.end()]):
            return j,True
    raise ValueError('span')

def prefixes(tok,e,x):
    from pipeline import build_prompt
    p=build_prompt(tok,e['question'],e['context'])
    ids=tok(p)['input_ids']
    s,t=[tok.encode(a,add_special_tokens=False) for a in scripts(e)]
    require(s and t and x and all(tok(p+a)['input_ids']==ids+b for a,b in zip(scripts(e),(s,t))),'token boundary')
    j,hit=boundary(tok,x)
    k=min(len(x),len(s))
    return dict(script=ids+s,alternate=ids+t,natural=ids+x[:j],equal_natural=ids+x[:k],
                equal_script=ids+s[:k]),dict(boundary=hit,natural_n=j,script_n=len(s),matched_n=k)

def metric(z,ids,stop):
    import torch
    x=z.detach().cpu().double().clone()
    require(bool(x.isfinite().all()),'logits')
    s=list(stop)
    prob=float(x.softmax(0)[s].sum())
    ix=sorted(set(ids))
    a=x[ix]
    x[ix]=torch.where(a<0,a*1.1,a/1.1)
    greedy=int(x.argmax().item() in s)
    best=x[s].max().item()
    x[s]=-torch.inf
    return dict(prob=prob,margin=best-x.max().item(),decision=greedy)

def score(model,rows,stop):
    import torch
    with torch.no_grad():
        def one(ids):
            t=torch.tensor([ids],device='xpu')
            y=model(input_ids=t,attention_mask=torch.ones_like(t),use_cache=False,logits_to_keep=1)
            return metric(y.logits[0,-1],ids,stop)
        out=[]
        for row in rows:
            cache={}
            for ids in row.values():
                if tuple(ids) not in cache:cache[tuple(ids)]=one(ids)
            out.append({k:cache[tuple(ids)] for k,ids in row.items()})
        return out

def measure(v,check):
    import torch,runner,cross_v1 as C,eos_v1 as E
    ex=L.inputs()
    r,edits,labels=source(v,ex)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    if v==VERSIONS[0]:
        model,tok,u,w=L.preflight()
        model.set_attn_implementation('eager')
        fp,stop=L.CFG['fingerprint'],E.EOS
        def apply(alpha):L.apply(model,u,w,alpha)
    else:
        model,tok,_=C.load()
        fp,stop=C.FP,C.STOP
        u=torch.load(r/'direction.pt',map_location='xpu',weights_only=True)
        def apply(alpha):
            require(C.intervene(model,u,alpha)==read(r/'selection.json')['columns'],'columns')
    rows=[]
    for e,a,y in zip(ex,edits,labels,strict=True):
        require(tok.decode(a['ids'],skip_special_tokens=True)==a['text'],'decode')
        row,meta=prefixes(tok,e,a['ids'])
        rows.append(row)
        y.update(meta)
    if check:
        toy=dict(question='What is the flag color?',context='The flag is green.',condition='supporting',gold_answer='green')
        rows=[prefixes(tok,toy,tok.encode('The flag is green. More.',add_special_tokens=False))[0]]
    base=score(model,rows,stop)
    with runner.edit_session(model,[23]):
        apply(0)
        require(runner.weights_fingerprint(model)==fp and score(model,rows[:1],stop)==base[:1],'zero')
    with runner.edit_session(model,[23]):
        apply(8)
        require(runner.weights_fingerprint(model)!=fp,'edit')
        edit=score(model,rows,stop)
    require(runner.weights_fingerprint(model)==fp,'restore')
    if check:
        print(v,'verified sources, prefixes and synthetic XPU replay')
        return
    for y,a,b in zip(labels,base,edit,strict=True):
        y.update(base=a,edit=b)
        for k in a:
            for f in a[k]:y[k+'_'+f]=a[k][f]-b[k][f]
    return labels

def analyze(rows,draws=10000):
    keys=['length','natural_n']+[p+'_'+f for p in ['natural','script','alternate','equal_natural','equal_script']
                                  for f in ['prob','margin','decision']]
    facts=sorted(set(x['fact'] for x in rows))
    ix={f:i for i,f in enumerate(facts)}
    rng=np.random.default_rng(0)
    weights=rng.multinomial(len(facts),np.full(len(facts),1/len(facts)),size=draws).astype(float)
    groups={}
    for x in rows:groups.setdefault(x['model']+'/'+x['condition'],[]).append(x)
    report={}
    for event in ['gain','stop','harm']:
        detail={}
        counts=0
        numer=np.zeros(len(keys))
        bn=np.zeros(draws)
        bd=np.zeros(draws)
        for group,H in sorted(groups.items()):
            a=[x for x in H if x[event]]
            b=[x for x in H if not x[event]]
            require(len(set(x['fact'] for x in H))==len(H),'repeated fact in cell')
            info=dict(events=len(a),n=len(H),fallback=sum(not x['boundary'] for x in H),auc=None)
            detail[group]=info
            if not a or not b:continue
            def matrix(k):
                u=np.array([x[k] for x in a])[:,None]
                v=np.array([x[k] for x in b])[None,:]
                return (u>v)+0.5*(u==v)
            matrices=[matrix(k) for k in keys]
            sums=np.array([float(m.sum()) for m in matrices])
            n=len(a)*len(b)
            info['auc']=dict(zip(keys,(sums/n).tolist()))
            counts+=n
            numer+=sums
            if event=='gain':
                wa=weights[:,[ix[x['fact']] for x in a]]
                wb=weights[:,[ix[x['fact']] for x in b]]
                diff=matrices[keys.index('natural_prob')]-matrices[keys.index('script_prob')]
                bn+=((wa@diff)*wb).sum(1)
                bd+=wa.sum(1)*wb.sum(1)
        report[event]=dict(cells=detail,pairs=counts,auc=dict(zip(keys,(numer/counts).tolist())) if counts else None)
        if event=='gain':
            require(counts>0 and np.any(bd>0),'no gain pairs')
            auc=report[event]['auc']
            ci=np.percentile(bn[bd>0]/bd[bd>0],[2.5,97.5]).tolist()
            report['primary']=dict(delta=auc['natural_prob']-auc['script_prob'],ci=ci,
                valid=int(sum(bd>0)),natural_advantage=bool(ci[0]>0))
    return report

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('cmd',choices=['check','first','second','score'])
    cmd=ap.parse_args().cmd
    if cmd=='check':
        for v in VERSIONS:measure(v,True)
        return
    head=frozen()
    if cmd=='first':
        RUN.mkdir()
        write(RUN/'start.json',dict(commit=head,utc=datetime.now(timezone.utc).isoformat()))
    require(read(RUN/'start.json')['commit']==head,'start')
    rows=[]
    for v,stage in zip(VERSIONS,['first','second']):
        path=RUN/(v+'.json')
        seal=RUN/(v+'.sha.json')
        if cmd==stage:
            require(not path.exists() and not seal.exists(),'already measured')
            data=measure(v,False)
            require(frozen()==head,'checkout changed')
            write(path,data)
            write(seal,dict(commit=head,sha=sha(path)))
            return
        require(read(seal)==dict(commit=head,sha=sha(path)),'changed replay')
        data=read(path)
        _,_,labels=source(v,L.inputs())
        for x,y in zip(data,labels,strict=True):
            require(all(x[k]==y[k] for k in y),'labels changed')
        rows.extend(data)
    require(len(rows)==864 and len(set(x['fact'] for x in rows))==144,'coverage')
    write(RUN/'results.json',dict(commit=head,inputs={v:sha(RUN/(v+'.json')) for v in VERSIONS},results=analyze(rows)))

if __name__=='__main__':
    main()
