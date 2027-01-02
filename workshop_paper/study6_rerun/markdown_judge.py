"""Added after the ratings, with markdown.py. Same judge on the second model's answers with asterisks removed."""
import os,sys,json; G,S=os.environ['G'],os.environ['S']; sys.path.insert(0,G); sys.dont_write_bytecode=True; sys.argv=['x','none']
from judge import GroundingJudge
from data import load_jsonl
from held import boot
ex=load_jsonl(G+'/data/length_v1.jsonl'); raw=json.load(open('answers.json')); j=GroundingJudge(S+'/models/nli',device='cpu'); F=[e.fact_id for e in ex]; old=json.load(open('scores.json')); o={}; P=lambda b:[round(x,4) for x in b]; J={}
for m,arm in (('base','base'),('winner','edit')):
    A=[r['text'].replace('*','') for r in raw[arm]]; J[m]=[float(s.score) for s in j.score_batch([(e.context,a) for e,a in zip(ex,A)])]
O={m:[z['judge'] for z in old if z['model']==m] for m in J}
for nm,s in (('as scored',O),('asterisks removed',J)):
    o[nm]={}
    for c in ('all','supporting','insufficient','contradicting'):
        k=[i for i,e in enumerate(ex) if c in ('all',e.condition)]; b=boot([s['winner'][i]-s['base'][i] for i in k],[F[i] for i in k]); o[nm][c]=dict(means=[sum(s[m][i] for i in k)/len(k) for m in s],change=list(b)); print(nm,c,[round(x,3) for x in o[nm][c]['means']],P(b))
json.dump(o,open('markdown_judge.json','w'),indent=1)
