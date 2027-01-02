# Analysis for earlier_facts_review/PLAN.md. Written before any rating was seen.
import os,sys,json,csv,random,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from held import *
S=os.environ['S']; key=json.load(open(S+'/labkey/key.json')); T=('supporting','insufficient','contradicting')
def read(p): 
    d={r[0].strip():(int(r[1]),r[2].strip()) for r in csv.reader(open(p)) if r}; return d
def raters():
    A,Bb={}, {}
    for i in (1,2,3): A.update(read(f'{S}/labout/A{i}.csv')); Bb.update(read(f'{S}/labout/B{i}.csv'))
    rows={z['row'] for z in key}; assert set(A)==rows and set(Bb)==rows,(len(A),len(Bb),len(rows)); 
    for d in (A,Bb): assert all((v==1)==(c=='-') and c in '-XVGU' for v,c in d.values()),[k for k,(v,c) in d.items() if (v==1)!=(c=='-')][:5]
    return A,Bb
def auc(p,n): return sum((a>b)+.5*(a==b) for a in p for b in n)/(len(p)*len(n)) if p and n else float('nan')
def analyse(final,reason,show=print):
    look={(z['id'],z['answer']):z['row'] for z in key}; lab=lambda r:final[look[(r['id'],r['generated'].strip())]]; why=lambda r:reason[look[(r['id'],r['generated'].strip())]]
    f2=lambda b:' '.join(f'{100*x:+.2f}' for x in b); O={}
    for nm,ix in [('all',range(291))]+[(c,[i for i,x in enumerate(B) if x['condition']==c]) for c in T]:
        ff=[F[i] for i in ix]; dl=[lab(W[i])-lab(B[i]) for i in ix]; dc=[float(v3(W[i]))-float(v3(B[i])) for i in ix]; dj=[W[i]['judge_score']-B[i]['judge_score'] for i in ix]
        O[nm]=dict(n=len(ix),base=sum(lab(B[i]) for i in ix),edited=sum(lab(W[i]) for i in ix),cb=sum(v3(B[i]) for i in ix),cw=sum(v3(W[i]) for i in ix),rated=boot(dl,ff),checker=boot(dc,ff),judge=boot(dj,ff),gap=boot([a-b for a,b in zip(dl,dc)],ff),lost=sum(d<0 for d in dl),won=sum(d>0 for d in dl))
        o=O[nm]; show(f"{nm:14s} n {o['n']} rated {o['base']}->{o['edited']} ({f2(o['rated'])}) lost/won {o['lost']}/{o['won']} | checker {o['cb']}->{o['cw']} ({f2(o['checker'])}) | judge x100 ({f2(o['judge'])}) | rated-checker ({f2(o['gap'])})")
    show('\nchecker against ratings, per answer: TP FP FN TN, and judge AUROC')
    for nm,R in (('unedited',B),('edited',W),('both',B+W)):
        for c in ('all',)+T:
            x=[r for r in R if c=='all' or r['condition']==c]; q=collections.Counter((bool(v3(r)),lab(r)) for r in x); a=auc([r['judge_score'] for r in x if lab(r)],[r['judge_score'] for r in x if not lab(r)])
            O[nm,c]=(q[True,1],q[True,0],q[False,1],q[False,0],a); show(f'{nm:9s}{c:14s}',*O[nm,c][:4],f'agree {100*(q[True,1]+q[False,0])/len(x):.1f}%',f'AUROC {a:.3f}')
    O['why']=collections.Counter((B[i]['condition'],why(W[i])) for i in range(291) if lab(B[i]) and not lab(W[i])); show('\nreasons for answers lost after the edit',dict(O['why']))
    O['why_checker_pass']=collections.Counter((W[i]['condition'],why(W[i])) for i in range(291) if v3(W[i]) and not lab(W[i])); show('edited answers the checker passes and the rating fails',dict(O['why_checker_pass']))
    for m in ('random_direction','random_columns','random_layers','fully_random'):
        R=load(f'ctrl_{m}_s0'); d=boot([lab(r)-lab(b) for r,b in zip(R,B)],F); e=boot([lab(w)-lab(r) for w,r in zip(W,R)],F); k=boot([float(v3(r))-float(v3(b)) for r,b in zip(R,B)],F); O[m]=(d,e,k); show(f'{m:17s} rated {sum(map(lab,R))} vs unedited ({f2(d)}) | edit minus random ({f2(e)}) | checker ({f2(k)})')
    return O
