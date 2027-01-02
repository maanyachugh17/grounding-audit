# PLAN_SELECTION.md. Written before computing. Uses numpy from the rerun environment.
import os,sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, extra192 as e
from sweep192 import *
fs=sorted(set(FS)); ix=[[i for i,x in enumerate(FS) if x==f] for f in fs]; K={'rated':lambda r:float(e.L2(r)),'judge':lambda r:r['judge_score'],'v2':lambda r:float(r['correct_behavior']),'v3':lambda r:float(v3(r))}
D={k:np.array([[sum(f(R0[n][i])-f(B0[i]) for i in q) for q in ix] for n in names]) for k,f in K.items()}   # edits x facts
words=np.array([st.mean(wd(r) for r in R0[n]) for n in names]); bw=st.mean(map(wd,B0)); short=words<=1.5*bw; w=names.index('L23_a8_k64'); w2=names.index('L23_a8_k32')
def top(s,mask=None):
    s=np.where(mask,s,-np.inf) if mask is not None else s; return np.flatnonzero(s>=s.max()-1e-9)
def main(show=print):
    O={}; T={k:v.sum(1) for k,v in D.items()}
    for lab_,k,m in (('judge','judge',None),('judge, length limit','judge',short),('checker v3','v3',None),('checker v2','v2',None)):
        t=top(T[k],m); O['full',lab_]=([names[i] for i in t],float(T['rated'][t].mean()),[int(round(x)) for x in T['rated'][t]]); show(lab_,'picks',O['full',lab_])
    O['v3 rank']=(int((T['v3']>T['v3'][w]+1e-9).sum())+1,int((abs(T['v3']-T['v3'][w])<1e-9).sum())); show('chosen edit under v3: rank',O['v3 rank'],'(rank, number tied)'); show('edits dropped by the length limit',[names[i] for i in np.flatnonzero(~short)])
    rng=np.random.default_rng(0); res={k:[] for k in ('judge','judge, length limit','checker v3','checker v2')}; longpick=0; rk=[]; n=0
    for _ in range(10000):
        d=rng.integers(0,32,32); c=np.bincount(d,minlength=32); out=c==0; n+=1
        R=D['rated'][:,out].sum(1)/(3*out.sum())*100
        for lab_,k,m in (('judge','judge',None),('judge, length limit','judge',short),('checker v3','v3',None),('checker v2','v2',None)):
            t=top(D[k]@c,m); res[lab_].append(R[t].mean())
            if lab_=='judge': longpick+=np.isin(t,(w,w2)).mean()
        r=D['rated']@c; rk.append(1+int((r<r[w]-1e-9).sum()))
    for k,v in res.items(): v=np.array(v); O['boot',k]=(float((v<-1e-9).mean()),float(v.mean())); show(k,'harmful on left-out facts',round(O['boot',k][0],4),'mean rated change',round(O['boot',k][1],3))
    O['long']=longpick/n; O['rank']=[int(x) for x in np.percentile(rk,[2.5,50,97.5])]; show('judge picks a long-answer edit',round(O['long'],4),'| rank from worst 2.5/50/97.5%',O['rank']); return O
if __name__=='__main__':
    O=main(); json.dump({'|'.join(k) if isinstance(k,tuple) else k:v for k,v in O.items()},open(os.environ['W']+'/earlier_facts_review/selection_results.json','w'),indent=1)
