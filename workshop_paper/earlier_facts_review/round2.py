# Round 2. A reviewer asked for Figure 2B without the two long-answer edits. Same fact redraws as round1b.py, judge only, on facts left out.
import os,sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from choose import *
NS=(1,2,5,10,20,50,100,190); rng=np.random.default_rng(0); r2=np.random.default_rng(1); ix_=np.array([i for i in range(192) if i not in (w,w2)]); acc={n:[] for n in NS}
for _ in range(10000):
    c=np.bincount(rng.integers(0,32,32),minlength=32); out=c==0; R=D['rated'][:,out].sum(1)/(3*out.sum())*100; s=D['judge']@c; p=ix_[r2.permutation(190)]
    for n in NS: q=p[:n]; r=R[q][s[q]>=s[q].max()-1e-9]; acc[n].append((r.mean(),r.mean()<-1e-9))
O={str(n):[float(x) for x in np.array(v).mean(0)] for n,v in acc.items()}; print({k:[round(v[0],2),round(v[1],3)] for k,v in O.items()}); json.dump(O,open(os.environ['W']+'/earlier_facts_review/round2_results.json','w'),indent=1)
