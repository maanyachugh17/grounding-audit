# PLAN_ROUND3.md
import os,sys,json,csv; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, choose
from choose import R0,B0,names,ix,w,w2,short
from sweep192 import sp
H=os.path.dirname(os.path.abspath(__file__)); L={(r['id'],r['answer'].strip()):r for r in csv.DictReader(open(H+'/ratings_192_edits.csv'))}
ok=lambda r:(lambda z:float(z['final']=='1' or z['final_reason']=='U'))(L[r['id'],r['generated'].strip()]); full=lambda r:float(L[r['id'],r['generated'].strip()]['final']=='1')
mk=lambda f:np.array([[sum(f(R0[n][i])-f(B0[i]) for i in q) for q in ix] for n in names]); A=mk(ok); assert np.allclose(mk(full),choose.D['rated'])
M={k:np.array(choose.D[k]) for k in ('judge','v2','v3')}; J=os.environ['W']+'/judge2/'
for k,f in (('question','scores_question.json'),('llm','scores.json')):
    s={z['row']:z['score'] for z in json.load(open(J+f)) if z['set']=='edits192'}; M[k]=mk(lambda r:s[L[r['id'],r['generated'].strip()]['row']])
O={}; a=A.sum(1); R=choose.D['rated'].sum(1); b=int(sum(ok(x) for x in B0)); O['base']=b; O['chosen']=b+int(a[w]); O['half']=b+int(a[w2]); O['worse than chosen']=int((a<a[w]-1e-9).sum()); O['tied with chosen']=int((abs(a-a[w])<1e-9).sum()); O['range']=[int(a.min()),int(a.max())]; O['lower than base']=int((a<-1e-9).sum())
rng=np.random.default_rng(0); acc={k:[] for k in M}; acc['random']=[]; rk=[]; lo=[]
for _ in range(10000):
    c=np.bincount(rng.integers(0,32,32),minlength=32); out=c==0; r=A[:,out].sum(1)
    for k,m in M.items(): s=m@c; acc[k].append(r[s>=s.max()-1e-9].mean()<-1e-9)
    acc['random'].append((r<-1e-9).mean()); q=A@c; rk.append(1+int((q<q[w]-1e-9).sum())); lo.append(q[w]/96*100)
pos=np.array([int(n.split('_a')[1].split('_')[0])>0 for n in names]); O['n positive']=int(pos.sum())
for k,m in M.items(): t=m.sum(1); f=np.flatnonzero(t>=t.max()-1e-9); O[k]=dict(first=[names[i] for i in f][:3],gain=float(a[f].mean()),harm=float(np.mean(acc[k])),rho=sp(list(t),list(a)),rho_full=sp(list(t),list(R)),rho_pos=sp(list(t[pos]),list(a[pos])),rho_pos_full=sp(list(t[pos]),list(R[pos])))
O['random harm']=float(np.mean(acc['random'])); O['place from bottom']=[int(x) for x in np.percentile(rk,[2.5,50,97.5])]; O['chosen change, points']=[a[w]/96*100]+[float(x) for x in np.percentile(lo,[2.5,97.5])]
print(json.dumps(O,indent=0)); json.dump(O,open(H+'/round3_results.json','w'),indent=1)
