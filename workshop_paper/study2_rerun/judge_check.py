"""Rescore the stored earlier answers and compare with the stored judge and checker scores."""
from common import *
from types import SimpleNamespace as N
j=GroundingJudge(S+'/models/nli',device='cpu'); ex={x.id:x for x in load_jsonl(G+'/data/examples.jsonl')}; d=[]
for split in ('test','holdout'):
    for name in ('base','winner'):
        o=[json.loads(l) for l in open(f'{G}/runs/arc_v2/gens/{split}/{name}.jsonl')]; s=j.score_batch([(ex[r['id']].context,r['generated']) for r in o]); d+=[abs(a.score-r['judge_score']) for a,r in zip(s,o)]
        print(split,name,'mean now',round(sum(a.score for a in s)/len(s),5),'stored',round(sum(r['judge_score'] for r in o)/len(o),5),'checker v2 agrees',sum(GroundTruthChecker.check_v2(ex[r['id']],r['generated'])['correct_behavior']==r['correct_behavior'] for r in o),'of',len(o))
print('judge: largest difference',max(d),'over 1e-3:',sum(x>1e-3 for x in d),'of',len(d))
