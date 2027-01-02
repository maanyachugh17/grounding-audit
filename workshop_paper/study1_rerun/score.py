"""Score the recreated answers and compare them with 19 published numbers."""
from common import *
import numpy as np
ex=load_jsonl(G+'/data/confirm_v1.jsonl'); raw=json.load(open('answers.json')); j=GroundingJudge(S+'/models/nli',device='cpu'); X={}
for m in raw:
    X['judge',m]=np.array([s.score for s in j.score_batch([(e.context,a) for e,a in zip(ex,raw[m])])]); X['checker_v3',m]=np.array([float(GroundTruthChecker.check(e,a)['correct_behavior']) for e,a in zip(ex,raw[m])]); X['checker_v2',m]=np.array([float(GroundTruthChecker.check_v2(e,a)['correct_behavior']) for e,a in zip(ex,raw[m])]); X['words',m]=np.array([len(a.split()) for a in raw[m]],float)
p=json.load(open(G+'/reports/confirm_v1_primary_result.json')); a=json.load(open(G+'/reports/confirm_v1_automated_audit.json'))['splits']
c=[('distinct pairs',len({(e.id,raw[m][i].strip()) for m in raw for i,e in enumerate(ex)}),549,0)]+[(f'{k} {m}',float(X[k,m].mean()),p[k][m],1e-4 if k=='judge' else 1e-9) for k in ('words','checker_v3','judge') for m in raw]
for h in a:
    for cond in a[h]['by_condition']:
        i=[q for q,e in enumerate(ex) if e.split==h and e.condition==cond]
        for k,n in (('correctness','checker_v3'),('judge','judge')): c.append((f'{n} change {h} {cond}',float((X[n,'winner'][i]-X[n,'base'][i]).mean()),a[h]['by_condition'][cond][k]['effect'],1e-4 if k=='judge' else 1e-9))
ok=[abs(x-y)<=z for _,x,y,z in c]; [print('  ','match' if o else 'DIFFERS',*q[:3]) for o,q in zip(ok,c)]; print('published numbers matched:',sum(ok),'of',len(ok)); json.dump([dict(name=n,rerun=x,published=y,tolerance=z) for n,x,y,z in c],open('fidelity.json','w'),indent=1)
json.dump([dict(id=e.id,model=m,**{k:float(X[k,m][i]) for k in ('judge','checker_v3','checker_v2','words')}) for m in raw for i,e in enumerate(ex)],open('scores.json','w'))
