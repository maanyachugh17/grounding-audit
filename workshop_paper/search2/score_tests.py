"""PLAN.md, analysis 4. Scores the test answers with the same three scores."""
import sys,scores,json; from scores import *; from sheets import source
s=sys.argv[1]; ex,arms=source(s); E=load_jsonl(f"{G}/data/{ {'A':'confirm_v1','B':'length_v1'}[s] }.jsonl"); U=sorted({(i,t.strip()) for v in arms.values() for i,t in enumerate(v)}); r=scores.score([(E[i],t) for i,t in U]); json.dump([dict(i=i,id=E[i].id,answer=t,**z) for (i,t),z in zip(U,r)],open(H+f'test_{s}_scores.json','x')); print('scored',s,len(U))
