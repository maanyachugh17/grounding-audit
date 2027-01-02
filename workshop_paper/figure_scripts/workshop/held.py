import json,glob,os,re,sys,random,statistics as st
sys.dont_write_bytecode=True
G=os.environ['G']; sys.path.insert(0,G)
from types import SimpleNamespace as N
from judge import GroundTruthChecker as K
ex={e['id']:e for e in map(json.loads,open(G+'/data/examples.jsonl'))}
def load(name): 
    r=[]
    for s in ('test','holdout'): r+=[json.loads(l) for l in open(f'{G}/runs/arc_v2/gens/{s}/{name}.jsonl')]
    return r
B,W=load('base'),load('winner'); assert len(B)==291 and [x['id'] for x in B]==[x['id'] for x in W]
wd=lambda r:len(r['generated'].split()); v3=lambda r:K.check(N(**ex[r['id']]),r['generated'])['correct_behavior']
def boot(d,f,n=10000,seed=0):
    by={}; [by.setdefault(k,[]).append(x) for k,x in zip(f,d)]; c=[(sum(v),len(v)) for v in by.values()]; rng=random.Random(seed); o=[]
    for _ in range(n):
        s=rng.choices(c,k=len(c)); o.append(sum(a for a,_ in s)/sum(b for _,b in s))
    o.sort(); return sum(d)/len(d),o[int(.025*n)],o[int(.975*n)-1]
F=[x['fact_id'] for x in B]
def eff(R,g): return [float(g(b))*-1+float(g(a)) for a,b in zip(R,B)]
if __name__=='__main__':
    print('words base',st.mean(map(wd,B)),'winner',st.mean(map(wd,W)),'diff',boot(eff(W,wd),F))
    print('checker v3 pooled',boot(eff(W,v3),F),'v2',boot(eff(W,lambda r:r['correct_behavior']),F),'judge',boot(eff(W,lambda r:r['judge_score']),F))
    for c in ('supporting','insufficient','contradicting'):
        ix=[i for i,x in enumerate(B) if x['condition']==c]; print(c,len(ix),'v3 base/win',sum(v3(B[i]) for i in ix),sum(v3(W[i]) for i in ix),'words',st.mean(wd(B[i]) for i in ix),st.mean(wd(W[i]) for i in ix),'judge',st.mean(B[i]['judge_score'] for i in ix),st.mean(W[i]['judge_score'] for i in ix))
    allr=[]
    for fam in ('random_direction','random_columns','random_layers','fully_random'):
        v=[]
        for s in range(30):
            R=load(f'ctrl_{fam}_s{s}'); assert [x['id'] for x in R]==[x['id'] for x in B]
            v.append((st.mean(map(wd,R)),sum(map(v3,R))/291,st.mean(x['judge_score'] for x in R),sum(a['generated']==b['generated'] for a,b in zip(R,B))/291))
        allr+=v; print(fam,'words mean/min/max',round(st.mean(x[0] for x in v),2),round(min(x[0] for x in v),2),round(max(x[0] for x in v),2),'| unchanged answers',round(st.mean(x[3] for x in v),2),round(min(x[3] for x in v),2),'| v3 change mean/min/max',*[round(100*(q-sum(map(v3,B))/291),2) for q in (st.mean(x[1] for x in v),min(x[1] for x in v),max(x[1] for x in v))])
    print('edited identical to base',sum(a['generated']==b['generated'] for a,b in zip(W,B)),'random edits with words >= winner',sum(x[0]>=st.mean(map(wd,W)) for x in allr),'max',max(x[0] for x in allr))
