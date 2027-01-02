# PLAN_ROUND3.md: lengths for step 4, and the table for step 6
import os,sys,json,csv,statistics as st; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.environ['S']+'/reanalysis']
import numpy as np, choose
from choose import R0,B0,names,w
from sweep192 import sp
from held import boot
W,G=os.environ['W'],os.environ['G']; H=os.path.dirname(os.path.abspath(__file__)); O={}
L={(r['id'],r['answer'].strip()):r for r in csv.DictReader(open(H+'/ratings_192_edits.csv'))}; lab=lambda r:int(L[r['id'],r['generated'].strip()]['final']=='1'); E=R0[names[w]]; n=lambda r:len(r['generated'].split())
k=[i for i in range(96) if not lab(B0[i]) and not lab(E[i])]; O['both fail']=[len(k),st.mean(n(B0[i]) for i in k),st.mean(n(E[i]) for i in k),sum(E[i]['judge_score']>B0[i]['judge_score'] for i in k)]; k=[i for i in range(96) if i not in k]; O['others']=[len(k),st.mean(n(B0[i]) for i in k),st.mean(n(E[i]) for i in k),sum(E[i]['judge_score']-B0[i]['judge_score'] for i in k)/96]
T=('supporting','insufficient','contradicting')
def add(s,rows,get,fact): # rows: list of ids with type
    for t in T:
        e=[i for i,x in rows if x==t]
        for q in ('rated','checker','judge'): O[f'{s}|{t}|{q}']=boot([get(i,'winner',q)-get(i,'base',q) for i in e],[fact(i) for i in e])
for s,f,v in (('study1_rerun','confirm_v1',None),('study2_rerun','length_v1','long'),('study6_rerun','length_v1',None)):
    fx={json.loads(x)['id']:json.loads(x) for x in open(f'{G}/data/{f}.jsonl')}; z={(x['id'],x['model']):x for x in json.load(open(f'{W}/{s}/scores.json')) if v is None or x['view']==v}; c={(r['id'],q):int(r['final']=='1') for r in csv.DictReader(open(f'{W}/{s}/ratings.csv')) for q in r['models'].split('|')}
    add(s,[(i,e['condition']) for i,e in fx.items()],lambda i,m,q:c[i,m] if q=='rated' else z[i,m]['checker_v3' if q=='checker' else 'judge'],lambda i:fx[i]['fact_id'])
for k,v in O.items(): print(k,np.round(v,3))
json.dump(O,open(H+'/round3d_results.json','w'),indent=1)
