"""PLAN.md, 'Analysis'. Written while the search was running, before any of its answers was scored or read."""
import sys,csv; from sheets import *
import numpy as np
CS=('supporting','insufficient','contradicting'); KEYS=('judge','llm','checker','checker_raw'); P2=lambda b:[round(100*float(x),2) for x in b]
def boot(v,F,B=10000):
    f=sorted(set(F)); g=np.zeros(len(f)); c=np.zeros(len(f)); ix={q:j for j,q in enumerate(f)}
    for x,q in zip(v,F): g[ix[q]]+=x; c[ix[q]]+=1
    d=np.random.default_rng(0).integers(0,len(f),(B,len(f))); m=g[d].sum(1)/c[d].sum(1); return [float(g.sum()/c.sum()),*map(float,np.percentile(m,[2.5,97.5]))]
def labels(s): return {(int(z['i']),z['answer'].strip()):(int(z['final']),z['final_reason']) for z in csv.DictReader(open(H+f'ratings_{s}.csv'))}
def score_table(s): return {(z['i'],z['answer'].strip()):z for z in json.load(open(H+('search_scores.json' if s=='S' else f'test_{s}_scores.json')))}
RULE={'full':lambda v:float(v[0]),'additions':lambda v:float(v[0]==1 or v[1]=='U')}
def test(s,show=print):
    ex,arms=source(s); L,Z=labels(s),score_table(s); F=[e['fact_id'] for e in ex]; pk={k:v['edit'] for k,v in json.load(open(H+'picks.json'))['picks'].items()}; O=dict(n=len(ex),facts=len(set(F)),picks=pk); V={}; get=lambda a,f:[f(L[i,t.strip()]) for i,t in enumerate(arms[a])]
    for a in arms:
        V[a]={m:get(a,f) for m,f in RULE.items()}; V[a].update({k:[float(Z[i,t.strip()][k]) for i,t in enumerate(arms[a])] for k in KEYS}); V[a]['words']=[len(t.split()) for t in arms[a]]; V[a]['llm_pass']=[float(x>=.75-1e-9) for x in V[a]['llm']]
    for a in arms:
        o=O[a]=dict(totals={k:float(sum(v)) for k,v in V[a].items()},same_answer=sum(x.strip()==y.strip() for x,y in zip(arms[a],arms['base'])))
        if a=='base': show(s,'unedited',{k:round(v,2) for k,v in o['totals'].items()}); continue
        o['change']={k:boot([y-x for x,y in zip(V['base'][k],V[a][k])],F) for k in V[a]}; show('\n'+s,a,'picked by',[k for k,v in pk.items() if v==a],'| same answer as unedited',o['same_answer'],'of',len(ex))
        for k,v in o['change'].items(): show('  ',k,round(O['base']['totals'][k],1),'->',round(o['totals'][k],1),'change',P2(v) if k!='words' else [round(x,1) for x in v])
        o['by']={c:{m:[int(sum(V[q][m][i] for i,e in enumerate(ex) if e['condition']==c)) for q in ('base',a)]+boot([V[a][m][i]-V['base'][m][i] for i,e in enumerate(ex) if e['condition']==c],[F[i] for i,e in enumerate(ex) if e['condition']==c]) for m in RULE} for c in CS}; show('   by passage type',{c:(v['full'][:2],P2(v['full'][2:]),'additions allowed',v['additions'][:2]) for c,v in o['by'].items()})
        o['gap']={k+'/'+m:boot([(V[a][k][i]-V['base'][k][i])-(V[a][m][i]-V['base'][m][i]) for i in range(len(ex))],F) for k in ('checker','checker_raw','llm_pass') for m in RULE}; show('   score change minus rated change',{k:P2(v) for k,v in o['gap'].items()})
        o['flips']=[sum(x>y for x,y in zip(V['base']['full'],V[a]['full'])),sum(x<y for x,y in zip(V['base']['full'],V[a]['full']))]; r={}
        for i,t in enumerate(arms[a]):
            if V['base']['full'][i]>V[a]['full'][i]: q=ex[i]['condition']+' '+L[i,t.strip()][1]; r[q]=r.get(q,0)+1
        o['lost']=r; show('   correct to wrong, wrong to correct',o['flips'],r)
    j=pk['judge']; O['judge minus']={k:boot([V[j]['full'][i]-V[pk[k]]['full'][i] for i in range(len(ex))],F) for k in pk if k!='judge' and pk[k] in arms and pk[k]!=j}; show('\njudge pick minus other picks',{k:P2(v) for k,v in O['judge minus'].items()}); return O,V,F
def both(A,B,show=print):
    (oa,va,fa),(ob,vb,fb)=A,B; j=oa['picks']['judge']; o={m:boot([y-x for v in (va,vb) for x,y in zip(v['base'][m],v[j][m])],fa+fb) for m in RULE}; show('\nTests A and B together,',len(set(fa+fb)),'facts',{m:P2(v) for m,v in o.items()}); return o
def rank(x):
    u,inv,c=np.unique(np.round(x,9),return_inverse=True,return_counts=True); return (np.cumsum(c)-(c-1)/2)[inv]
def rho(x,y):
    a,b=rank(x),rank(y); return float(np.corrcoef(a,b)[0,1]) if a.std() and b.std() else float('nan')
def selection(show=print):
    ex,arms=source('S'); use,n=chosen(arms); L,Z=labels('S'),score_table('S'); F=[e['fact_id'] for e in ex]; fs=sorted(set(F)); ix=[[i for i,f in enumerate(F) if f==q] for q in fs]; names=[a for a in use if a!='base']; pk={k:v['edit'] for k,v in json.load(open(H+'picks.json'))['picks'].items()}
    val={**{m:(lambda f:lambda i,t:f(L[i,t]))(f) for m,f in RULE.items()},**{k:(lambda k:lambda i,t:float(Z[i,t][k]))(k) for k in KEYS}}; V={k:{a:np.array([f(i,t.strip()) for i,t in enumerate(arms[a])]) for a in use} for k,f in val.items()}
    D={k:np.array([[(v[a]-v['base'])[q].sum() for q in ix] for a in names]) for k,v in V.items()}; T={k:d.sum(1) for k,d in D.items()}; R=T['full']; O=dict(distinct=n,read=len(names),all_read=len(use)==len(arms),base={k:float(v['base'].sum()) for k,v in V.items()})
    show('distinct',n,'| edits read',len(names),'| unedited totals',{k:round(v,2) for k,v in O['base'].items()}); show('rated change across edits: rose, same, fell',*[int(f(R).sum()) for f in (lambda r:r>1e-9,lambda r:abs(r)<1e-9,lambda r:r<-1e-9)],'| best',R.max(),'worst',R.min(),'mean',round(R.mean(),3))
    O['rise same fall']=[int((R>1e-9).sum()),int((abs(R)<1e-9).sum()),int((R<-1e-9).sum())]; O['mean change']=float(R.mean())
    for k,a in pk.items():
        j=names.index(a); O['pick '+k]=dict(edit=a,rated=float(R[j]),additions=float(T['additions'][j]),ci=boot((V['full'][a]-V['full']['base']).tolist(),F),from_worst=int((R<R[j]-1e-9).sum())+1,tied=int((abs(R-R[j])<1e-9).sum()),score_change={q:float(T[q][j]/96) for q in KEYS}); show('pick of',k,O['pick '+k])
    rng=np.random.default_rng(0); dr=rng.integers(0,32,(10000,32)); C=np.stack([np.bincount(d,minlength=32) for d in dr])
    for k in ('judge','llm','checker'):
        b=[x for x in (rho(D[k]@c,D['full']@c) for c in C[:2000]) if x==x]; h=[]
        for s in range(2000): p=np.random.default_rng([1,s]).permutation(32); h.append(rho(D[k][:,p[:16]].sum(1),D['full'][:,p[16:]].sum(1)))
        O['rho '+k]=[rho(T[k],R),*map(float,np.percentile(b,[2.5,97.5]))]; O['split '+k]=[float(np.nanmean(h)),*map(float,np.nanpercentile(h,[2.5,97.5]))]; show(k,'rank correlation with ratings',[round(x,3) for x in O['rho '+k]],'| across halves',[round(x,3) for x in O['split '+k]])
    h=[]
    for s in range(2000): p=np.random.default_rng([1,s]).permutation(32); h.append(rho(D['full'][:,p[:16]].sum(1),D['full'][:,p[16:]].sum(1)))
    O['split ratings']=[float(np.nanmean(h)),*map(float,np.nanpercentile(h,[2.5,97.5]))]; show('ratings against themselves across halves',[round(x,3) for x in O['split ratings']])
    for k in ('judge','llm','checker','random'):
        m=[]
        for c in C:
            out=c==0; r=D['full'][:,out].sum(1)/(3*out.sum())*100
            if k=='random': m.append((r.mean(),(r<-1e-9).mean()))
            else: s=D[k]@c; q=r[s>=s.max()-1e-9].mean(); m.append((q,float(q<-1e-9)))
        O['left out '+k]=[float(x) for x in np.mean(m,0)]; show(k,'on facts left out: mean change',round(O['left out '+k][0],2),'loses correctness in',round(100*O['left out '+k][1],1),'% of redraws')
    j=pk['judge']; b,w=V['full']['base'],V['full'][j]; g=V['judge'][j]-V['judge']['base']; wd=lambda a:np.array([len(t.split()) for t in arms[a]]); O['gain']={}
    for nm,q in (('wrong before and after',(b==0)&(w==0)),('right before and after',(b==1)&(w==1)),('right to wrong',(b==1)&(w==0)),('wrong to right',(b==0)&(w==1))): O['gain'][nm]=dict(n=int(q.sum()),judge=float(g[q].sum()/96),words=[float(wd('base')[q].mean()),float(wd(j)[q].mean())] if q.any() else None)
    show("where our judge's gain came from",O['gain']); return O
if __name__=='__main__':
    O={}; A=test('A'); O['A']=A[0]
    if os.path.exists(H+'ratings_B.csv'): B=test('B'); O['B']=B[0]; O['A and B']=both(A,B)
    if os.path.exists(H+'ratings_S.csv'): print(); O['selection']=selection()
    json.dump(O,open(H+'results.json','w'),indent=1)
