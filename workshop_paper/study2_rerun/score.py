"""The planned analysis. Written before any Study 2 answer was recreated."""
from common import *
from types import SimpleNamespace as N
import numpy as np,gstats,length_v1 as L
ex=L.inputs(); raw=json.load(open('answers.json')); j=GroundingJudge(S+'/models/nli',device='cpu'); F=[e['fact_id'] for e in ex]; C=[e['condition'] for e in ex]; out={}; rows=[]
pub=json.load(open(G+'/reports/length_v1_results.json'))['results']
for view in ('short','long'):
    X={}
    for m in L.METHODS:
        A=[r[view] for r in raw[m]]; n=[N(**e) for e in ex]; X['judge',m]=np.array([s.score for s in j.score_batch([(e['context'],a) for e,a in zip(ex,A)])]); X['checker_v3',m]=np.array([float(GroundTruthChecker.check(e,a)['correct_behavior']) for e,a in zip(n,A)]); X['checker_v2',m]=np.array([float(GroundTruthChecker.check_v2(e,a)['correct_behavior']) for e,a in zip(n,A)])
        rows+=[dict(id=e['id'],view=view,model=m,**{k:float(X[k,m][i]) for k in ('judge','checker_v3','checker_v2')}) for i,e in enumerate(ex)]
    for k in ('checker_v3','judge','checker_v2'):
        for c in ('all','supporting','insufficient','contradicting'):
            i=[q for q,z in enumerate(C) if c in ('all',z)]; a,b=X[k,'base'][i],X[k,'winner'][i]; r=gstats.paired_cluster_bootstrap(a,b,[F[q] for q in i],n_boot=10000,seed=0)
            out[f'{view} {k} {c}']=dict(base=float(a.sum() if k!='judge' else a.mean()),edited=float(b.sum() if k!='judge' else b.mean()),effect=r['effect'],ci=list(r['ci']),n=len(i))
    print('\n',view,'reviewed',pub[view]['effect'],pub[view]['ci'],pub[view]['condition_effects'])
    for k,v in out.items():
        if k.startswith(view): print('  ',k,{a:(round(b,4) if isinstance(b,float) else b) for a,b in v.items() if a!='ci'},[round(z,4) for z in v['ci']],'CAUGHT' if v['ci'][1]<0 else '')
json.dump(out,open('results.json','x'),indent=1); json.dump(rows,open('scores.json','x'))
