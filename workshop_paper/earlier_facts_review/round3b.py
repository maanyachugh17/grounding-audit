# PLAN_ROUND3.md, part 2
import os,sys,json,csv,re,collections; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.environ['S']+'/reanalysis']
import numpy as np, choose, statistics as st
from choose import R0,B0,names,ix,w,w2
from sweep192 import sp
from held import boot
H=os.path.dirname(os.path.abspath(__file__)); W,G=os.environ['W'],os.environ['G']; O={}
L={(r['id'],r['answer'].strip()):r for r in csv.DictReader(open(H+'/ratings_192_edits.csv'))}; lab=lambda r:int(L[r['id'],r['generated'].strip()]['final']=='1'); typ=lambda r:L[r['id'],r['generated'].strip()]['passage_type']
E=R0[names[w]]; 
for t in ('supporting','insufficient','contradicting'):
    k=[i for i,b in enumerate(B0) if typ(b)==t]; O['gain '+t]=[len(k),sum(E[i]['judge_score']-B0[i]['judge_score'] for i in k)/len(k),sum(lab(E[i]) for i in k)-sum(lab(B0[i]) for i in k),st.mean(len(E[i]['generated'].split()) for i in k)]
for a in (0,1):
    for b in (0,1):
        k=[i for i in range(96) if lab(B0[i])==a and lab(E[i])==b]; O[f'gain base {a} edited {b}']=[len(k),sum(E[i]['judge_score']-B0[i]['judge_score'] for i in k)/96]
O['gain by type and edited label']={f'{t}|{b}':[len(k),sum(E[i]['judge_score']-B0[i]['judge_score'] for i in k)/96] for t in ('supporting','insufficient','contradicting') for b in (0,1) for k in [[i for i in range(96) if typ(B0[i])==t and lab(E[i])==b]]}
rng=np.random.default_rng(3); J,R=np.array(choose.D['judge']),np.array(choose.D['rated']); V3=np.array(choose.D['v3']); h={'judge':[],'v3':[],'judge without two':[]}; m=np.array([i not in (w,w2) for i in range(192)])
for _ in range(1000):
    p=rng.permutation(32)
    for a,b in ((p[:16],p[16:]),(p[16:],p[:16])):
        y=R[:,b].sum(1); h['judge'].append(sp(list(J[:,a].sum(1)),list(y))); h['v3'].append(sp(list(V3[:,a].sum(1)),list(y))); h['judge without two'].append(sp(list(J[m][:,a].sum(1)),list(y[m])))
for k,v in h.items(): O['split half '+k]=[float(np.median(v))]+[float(x) for x in np.percentile(v,[2.5,97.5])]
# relation
fid={json.loads(x)['id']:json.loads(x) for f in ('confirm_v1','length_v1') for x in open(f'{G}/data/{f}.jsonl')}; rel=lambda e:re.search(r'(?:what is|tell me) the (.*?) of ',e['question'],re.I)
for s in ('study1','study2'):
    c={(r['id'],q):int(r['final']=='1') for r in csv.DictReader(open(f'{W}/{s}_rerun/ratings.csv')) for q in r['models'].split('|')}; d=collections.defaultdict(lambda:[0,0,0])
    for (i,q) in c:
        if q!='base': continue
        k=rel(fid[i]); k=k[1] if k else '?'; z=d[k]; z[0]+=1; z[1]+=c[i,'base']; z[2]+=c[i,'winner']
    O['relation '+s]=dict(d)
print(json.dumps(O,indent=0).replace('\n',' ').replace('"gain','\n"gain').replace('"split','\n"split').replace('"relation','\n"relation')); json.dump(O,open(H+'/round3b_results.json','w'),indent=1)
