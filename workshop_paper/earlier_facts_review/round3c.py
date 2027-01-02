# PLAN_ROUND3.md, part 3
import os,sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, choose, csv
from choose import names,w,w2,ix,R0,B0
from sweep192 import sp
H=os.path.dirname(os.path.abspath(__file__)); O={}; R=np.array(choose.D['rated']); L={(r['id'],r['answer'].strip()):r['row'] for r in csv.DictReader(open(H+'/ratings_192_edits.csv'))}; s={z['row']:z['score'] for z in json.load(open(os.environ['W']+'/judge2/scores.json')) if z['set']=='edits192'}; g=lambda r:s[L[r['id'],r['generated'].strip()]]
M={'rated':R,'judge':np.array(choose.D['judge']),'v2':np.array(choose.D['v2']),'v3':np.array(choose.D['v3']),'llm':np.array([[sum(g(R0[n][i])-g(B0[i]) for i in q) for q in ix] for n in names])}
m=np.array([i not in (w,w2) for i in range(192)])
rng=np.random.default_rng(3); h={k:[] for k in M}; place=[]; self_={k:[] for k in M}
for _ in range(1000):
    p=rng.permutation(32)
    for a,b in ((p[:16],p[16:]),(p[16:],p[:16])):
        y=list(R[:,b].sum(1))
        for k,v in M.items(): h[k].append(sp(list(v[:,a].sum(1)),y)); self_[k].append(sp(list(v[:,a].sum(1)),list(v[:,b].sum(1))))
        y=np.array(y); place.append((y[w],float((y<y[w]-1e-9).mean())))
for k,v in h.items(): O['half score, other half rated, '+k]=[float(np.median(v))]+[float(x) for x in np.percentile(v,[2.5,97.5])]; O['own split half, '+k]=float(np.median(self_[k]))
O['same half, judge']=float(np.median([0])); rng=np.random.default_rng(0); acc={k:[] for k in M}
for _ in range(10000):
    c=np.bincount(rng.integers(0,32,32),minlength=32); out=c==0; r=R[:,out].sum(1)/(3*out.sum())*100
    for k,v in M.items(): q=v@c; t=r[q>=q.max()-1e-9].mean(); acc[k].append((t,t<-1e-9))
for k,v in acc.items(): a=np.array(v); O['choice by '+k]=[float(x) for x in a.mean(0)]+[float(x) for x in np.percentile(a[:,0],[2.5,97.5])]
ch=R[:,:]; O['edits that change no rating']=int((abs(R).sum(1)<1e-9).sum()); O['edits with net zero']=int((abs(R.sum(1))<1e-9).sum()); O['facts where the chosen edit loses, gains']=[int((R[w]<0).sum()),int((R[w]>0).sum())]; O['facts that ever change']=int((abs(R).sum(0)>0).sum()); O['share of all changes on the top 5 facts']=float(np.sort(abs(R).sum(0))[::-1][:5].sum()/abs(R).sum()); O['chosen edit, harm in other half']=float(np.mean([x<-1e-9 for x,_ in place]))
O.pop('same half, judge'); [print(k,np.round(v,3)) for k,v in O.items()]; json.dump(O,open(H+'/round3c_results.json','w'),indent=1)
