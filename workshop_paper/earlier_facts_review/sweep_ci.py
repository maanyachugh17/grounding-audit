# Planned rank correlations with the planned 10,000 draws (sweep192.py used the first 2,000 only). One process per row.
import os,sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
import extra192 as e
from sweep192 import *
fs=sorted(set(FS)); ix={f:[i for i,x in enumerate(FS) if x==f] for f in fs}
K={'rated':lambda r:float(e.L2(r)),'judge':lambda r:r['judge_score'],'v2':lambda r:float(r['correct_behavior']),'v3':lambda r:float(v3(r))}
D={k:{n:[sum(f(R0[n][i])-f(B0[i]) for i in ix[q]) for q in fs] for n in names} for k,f in K.items()}
big=[n for n in names if sum(a['generated']!=b['generated'] for a,b in zip(R0[n],B0))>=10]
def draws(): rng=random.Random(0); return [rng.choices(range(32),k=32) for _ in range(10000)]
def one(a):
    k,sel,lo,hi=a; S_=names if sel=='all' else big; dr=draws()[lo:hi]
    return [x for x in (sp([sum(D[k][n][j] for j in q) for n in S_],[sum(D['rated'][n][j] for j in q) for n in S_]) for q in dr) if x==x]
if __name__=='__main__':
    ks=[(k,s) for s in ('all','big') for k in ('judge','v2','v3')]; jobs=[(k,s,i,i+2500) for k,s in ks for i in range(0,10000,2500)]
    with Pool(max(2,min(8,(os.cpu_count() or 4)-2))) as p: R_=p.map(one,jobs,chunksize=1)
    o={}
    for i,(k,s) in enumerate(ks):
        S_=names if s=='all' else big; b=sorted(sum(R_[4*i:4*i+4],[])); o[f'{s} {k}']=(sp([sum(D[k][n]) for n in S_],[sum(D['rated'][n]) for n in S_]),b[int(.025*len(b))],b[int(.975*len(b))-1],len(b))
    json.dump(o,open(S+'/labkey/rho.json','w')); [print(k,len(names) if 'all' in k else len(big),[round(x,4) for x in v]) for k,v in o.items()]
