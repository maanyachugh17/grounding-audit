"""Fixed-benchmark length-matched controls. No model inference."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import argparse, os, secrets
import numpy as np
import length_v1 as L
from length_v1 import ROOT, require, read, write, sha, git

PARENT='c4cd34ea578e21ea2d465888d60449917d8930f6'
RAW='515de7598a757ef3170fe9ca7ff223512c2ed511a51f0e73023d36cd9a551f6d'
SOURCE=ROOT.parent/'grounding-audit-rescue_v1'/'runs/rescue_v1'
TAG='prereg/match_v1'
RUN=ROOT/'runs/match_v1'
N=50000
SEED=20261230

def frozen():
    head=git('rev-parse','HEAD')
    require(head==git('rev-parse','refs/tags/'+TAG+'^{commit}') and git('rev-parse','HEAD^')==PARENT,'registration')
    require(not git('status','--porcelain'),'dirty checkout')
    return head

def source(ex,folder):
    from transformers import AutoTokenizer
    import transformers
    require(transformers.__version__==L.CFG['versions']['transformers'] and np.__version__==L.CFG['versions']['numpy'],'versions')
    complete=read(folder/'complete.json')
    require(complete['commit']==PARENT and sha(folder/'private.json')==complete['raw_sha']==RAW,'source')
    arms=read(folder/'private.json')['arms']
    tok=AutoTokenizer.from_pretrained(L.CFG['model'],revision=L.CFG['revision'],local_files_only=True)
    decode=lambda ids:tok.decode(ids,skip_special_tokens=True)
    ids=[]
    target=[]
    for e,a,b in zip(ex,arms['edit'],arms['rescue'],strict=True):
        x,y=a['ids'],b['ids']
        require(len(x)<=128 and x[:len(y)]==y and not b['forced_continue'],'prefix')
        require(b['forced_stop']==int(len(y)<len(x)),'override')
        require(decode(x)==a['text'] and decode(y)==b['text'],'decoding')
        ids.append(x)
        target.append(len(y))
    require(len(ids)==432 and sum(len(x)>t for x,t in zip(ids,target))==174,'size')
    return ids,target,decode

def design(conditions,caps,target,strict):
    """Descending budget slots. At each step eligible recipients form a nested set."""
    groups=defaultdict(list)
    fixed=[]
    for i,(c,n,t) in enumerate(zip(conditions,caps,target,strict=True)):
        require(0<=t<=n,'infeasible')
        if strict and n==t:
            fixed.append(i)
        else:
            groups[c].append(i)
    plan=[]
    for c,idx in sorted(groups.items()):
        order=sorted(idx,key=lambda i:(-caps[i],i))
        slots=[]
        for j,k in enumerate(sorted((target[i] for i in idx),reverse=True)):
            m=sum(caps[i]>=k+int(strict) for i in order)
            require(m>j,'empty pool')
            slots.append((k,m))
        plan.append((order,slots))
    return fixed,plan

def marginals(plan,target):
    fixed,groups=plan
    probs=[defaultdict(float) for _ in target]
    for i in fixed:
        probs[i][target[i]]=1.
    for order,slots in groups:
        survive=np.ones(len(order))
        for j,(k,m) in enumerate(slots):
            den=m-j
            for pos in range(m):
                if survive[pos]>0:
                    probs[order[pos]][k]+=float(survive[pos])/den
            survive[:m]*=(den-1)/den
        require(np.all(survive==0),'unallocated')
        for k,n in Counter(target[i] for i in order).items():
            require(abs(sum(probs[i].get(k,0) for i in order)-n)<1e-9,'length mismatch')
    require(all(abs(sum(p.values())-1)<1e-10 and p.get(t,0)>0 for p,t in zip(probs,target)),'marginals')
    return probs

def sample(plan,target,rng,n):
    fixed,groups=plan
    draws=np.tile(np.asarray(target,dtype=np.int16),(n,1))
    rows=np.arange(n)
    for order,slots in groups:
        pool=np.tile(np.asarray(order,dtype=np.int32),(n,1))
        for j,(k,m) in enumerate(slots):
            ix=rng.integers(j,m,size=n)
            dst=pool[rows,ix]
            draws[rows,dst]=k
            pool[rows,ix]=pool[:,j].copy()
    return draws

def prepare(ex,ids,target,decode):
    caps=list(map(len,ids))
    cond=[e['condition'] for e in ex]
    plans=[design(cond,caps,target,s) for s in (False,True)]
    weights=[marginals(plan,target) for plan in plans]
    visible={}
    for i,x in enumerate(ids):
        for k in sorted({caps[i],target[i]} | set(weights[0][i]) | set(weights[1][i])):
            visible[i,k]=decode(x[:k])
    return plans,weights,visible

def stats(ex,caps,target,plans,weights,visible,labels,draws=N):
    require(set(labels)=={(i,text) for (i,k),text in visible.items()},'incomplete labels')
    y=np.full((len(ex),max(caps)+1),-1,dtype=np.int8)
    for (i,k),text in visible.items():
        y[i,k]=labels[i,text]
    ix=np.arange(len(ex))
    base=y[ix,caps]
    rescue=y[ix,target]
    result={'n':len(ex),'edit':float(base.mean()),'rescue':float(rescue.mean()),'mean_matched_tokens':float(np.mean(target))}
    for name,plan,w,seed in zip(('generic','same_subset'),plans,weights,(SEED,SEED+1)):
        expected=np.array([sum(p*y[i,k] for k,p in d.items()) for i,d in enumerate(w)])
        rng=np.random.Generator(np.random.PCG64(seed))
        totals=[]
        for j in range(0,draws,1000):
            a=sample(plan,target,rng,min(draws-j,1000))
            batch=y[ix,a]
            require(np.all(batch>=0),'unrated assignment')
            totals.extend(batch.sum(1).tolist())
        z=np.asarray(totals)
        tail=int(sum(z>=rescue.sum()))
        info=dict(expected_accuracy=float(expected.mean()),rescue_minus_control=float((rescue-expected).mean()),
                  control_minus_edit=float((expected-base).mean()),expected_gains=float(((1-expected)*rescue).sum()),
                  expected_losses=float((expected*(1-rescue)).sum()),draws=draws,at_least_rescue=tail,
                  upper_tail=float((tail+1)/(draws+1)),reference_accuracy_percentiles=(np.percentile(z,[2.5,50,97.5])/len(ex)).tolist(),
                  fixed_length_count=sum(len(d)==1 for d in w),expected_shortened=float(sum(1-d.get(c,0) for d,c in zip(w,caps))),
                  by_condition={})
        for c in sorted(set(e['condition'] for e in ex)):
            mask=np.array([e['condition']==c for e in ex])
            info['by_condition'][c]={k:float(v[mask].mean()) for k,v in
               [('edit',base),('rescue',rescue),('control',expected),('rescue_minus_control',rescue-expected)]}
        result[name]=info
    return result

def export(ex,visible,head):
    keys=sorted({(i,text) for (i,k),text in visible.items()})
    secrets.SystemRandom().shuffle(keys)
    RUN.mkdir()
    write(RUN/'keys.json',keys)
    L.sheet(RUN/'review.csv',keys,ex,range(len(keys)))
    write(RUN/'complete.json',dict(commit=head,source=RAW,utc=datetime.now(timezone.utc).isoformat(),
                                 keys=sha(RUN/'keys.json'),sheet=sha(RUN/'review.csv')))

def review(cmd,ex,head,prepared=None):
    meta=read(RUN/'complete.json')
    require(meta['commit']==head and meta['source']==RAW and meta['keys']==sha(RUN/'keys.json')
            and meta['sheet']==sha(RUN/'review.csv'),'changed inputs')
    keys=list(map(tuple,read(RUN/'keys.json')))
    require(len(set(keys))==len(keys),'duplicate')
    files=[RUN/'review_a.csv',RUN/'review_b.csv']
    ix=set(range(len(keys)))
    a,b=[L.ratings(f,keys,ex,ix) for f in files]
    diff=sorted(i for i in ix if a[i]!=b[i])
    seal=dict(commit=head,inputs=sha(RUN/'complete.json'),reviews=list(map(sha,files)))
    if cmd=='compare':
        write(RUN/'review_hashes.json',seal)
        L.sheet(RUN/'tiebreak.csv',keys,ex,diff)
        return
    require(read(RUN/'review_hashes.json')==seal,'reviews changed')
    t=L.ratings(RUN/'tiebreak.csv',keys,ex,set(diff))
    decisions=[t.get(i,a[i]) for i in range(len(keys))]
    lock=dict(**seal,tie=sha(RUN/'tiebreak.csv'),decisions=decisions)
    if cmd=='lock':
        write(RUN/'locked.json',lock)
        print('Locked SHA-256',sha(RUN/'locked.json'))
        return
    require(cmd=='score' and lock==read(RUN/'locked.json'),'lock')
    caps,target,plans,weights,visible=prepared
    scores=stats(ex,caps,target,plans,weights,visible,dict(zip(keys,decisions)))
    write(RUN/'results.json',dict(commit=head,locked_sha=sha(RUN/'locked.json'),results=scores))

if __name__=='__main__':
    os.environ['HF_HUB_OFFLINE']='1'
    ap=argparse.ArgumentParser()
    ap.add_argument('cmd',choices=['check','export','compare','lock','score'])
    ap.add_argument('--source',type=Path,default=SOURCE)
    args=ap.parse_args()
    ex=L.inputs()
    if args.cmd=='check':
        source(ex,args.source)
        print('Source, token prefixes, overrides and decoder verified. No new cuts or scores.')
    else:
        head=frozen()
        prepared=None
        if args.cmd in ('export','score'):
            if args.cmd=='export':
                require(not RUN.exists(),'existing export')
            else:
                require((RUN/'locked.json').is_file(),'lock required')
            ids,target,decode=source(ex,args.source)
            prepared=(list(map(len,ids)),target,*prepare(ex,ids,target,decode))
            require(frozen()==head,'checkout changed')
        if args.cmd=='export':
            export(ex,prepared[-1],head)
        else:
            review(args.cmd,ex,head,prepared)
