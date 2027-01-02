# PLAN_ROUND1.md, parts A2 and A3.
import os,sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from choose import *
NS=(1,2,5,10,20,50,100,192)
def main(show=print):
    O={}; rng=np.random.default_rng(0); r2=np.random.default_rng(1); acc={(k,n):[] for k in ('judge','v2','v3') for n in NS}
    for _ in range(10000):
        c=np.bincount(rng.integers(0,32,32),minlength=32); out=c==0; R=D['rated'][:,out].sum(1)/(3*out.sum())*100; S_={k:D[k]@c for k in ('judge','v2','v3')}; p=r2.permutation(192)   # the same fact redraws as choose.py
        for n in NS:
            q=p[:n]
            for k in S_:
                s=S_[k][q]; r=R[q][s>=s.max()-1e-9]; acc[k,n].append((r.mean(),r.mean()<-1e-9))
    for (k,n),v in acc.items(): a=np.array(v).mean(0); O[f'A2|{k}|{n}']=[float(a[0]),float(a[1])]; show('A2',k,n,'change on left-out facts',round(a[0],2),'lowered',round(a[1],3))
    T={k:v.sum(1) for k,v in D.items()}; ix_=np.array([i for i in range(192) if i not in (w,w2)]); rng=np.random.default_rng(2)
    for n in (1,2,5,10,20,50,100,190):
        P=np.array([rng.permutation(190)[:n] for _ in range(10000)]); q=T['judge'][ix_][P]; m=q>=q.max(1,keepdims=True)-1e-9; r=T['rated'][ix_][P]; a=float(((r*m).sum(1)/m.sum(1)).mean()/96*100); O[f'A3|{n}']=a; show('A3',n,round(a,2))
    return O
if __name__=='__main__': json.dump(main(),open(os.environ['W']+'/earlier_facts_review/round1b_results.json','w'),indent=1)
