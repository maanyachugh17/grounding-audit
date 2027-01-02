# PLAN_ROUND1.md. Written before computing.
import os,sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from choose import *
import extra as x1, held
def main(show=print):
    T={k:v.sum(1) for k,v in D.items()}; rng=np.random.default_rng(0); O={}
    for k in ('judge','v2','v3'):
        s=T[k]; r=T['rated']
        for n in (1,2,5,10,20,50,100,192):
            P=np.argsort(rng.random((10000,192)),axis=1)[:,:n]; q=s[P]; m=q>=q.max(1,keepdims=True)-1e-9; c=m.sum(1)
            a=((r[P]*m).sum(1)/c); h=(((r[P]<-1e-9)*m).sum(1)/c)
            O[f'A|{k}|{n}']=[float(q.max(1).mean()/96),float(a.mean()/96*100),float(h.mean())]; show('A',k,n,'own score',round(O[f'A|{k}|{n}'][0],4),'rated change, points',round(O[f'A|{k}|{n}'][1],2),'lowered',round(h.mean(),3))
    rng=np.random.default_rng(0); hz=[]; mv=[]
    for _ in range(10000):
        c=np.bincount(rng.integers(0,32,32),minlength=32); out=c==0; R=D['rated'][:,out].sum(1)/(3*out.sum())*100; hz.append((R<-1e-9).mean()); mv.append(R.mean())
    O['B']=[float(np.mean(hz)),float(np.mean(mv))]; show('B random pick loses on left-out facts',O['B'])
    v=held.v3; ok=lambda r:bool(x1.lab(r) or x1.why[x1.rw(r)]=='U')
    for nm,R in [('unedited',held.B),('selected',held.W)]+[(m,held.load(f'ctrl_{m}_s0')) for m in ('random_direction','random_columns','random_layers','fully_random')]:
        O['C|'+nm]=[sum(bool(v(r)) and not x1.lab(r) for r in R),sum(bool(v(r)) and not ok(r) for r in R),sum(x1.lab(r) for r in R),round(st.mean(wd(r) for r in R),2)]; show('C',nm,'passes a failing answer (full, additions), rated correct, words',O['C|'+nm])
    return O
if __name__=='__main__': json.dump(main(),open(os.environ['W']+'/earlier_facts_review/round1_results.json','w'),indent=1)
