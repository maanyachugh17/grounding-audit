"""PLAN.md, questions 1 to 3. Written before any answer was scored."""
import os,sys,csv,json; W,S,G=os.environ['W'],os.environ['S'],os.environ['G']; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,W+'/earlier_facts_review')
import numpy as np
import extra, held, choose, extra192 as e2
from held import boot
from sweep192 import sp
NS=(1,2,5,10,20,50,100,192); CS=('supporting','insufficient','contradicting')
def table(scores):
    """(set, id, answer) -> judge score between 0 and 1"""
    f={'edits192':'earlier_facts_review/ratings_192_edits.csv','study1':'study1_rerun/ratings.csv','study2':'study2_rerun/ratings.csv','earlier':'earlier_facts_review/ratings.csv'}; t,lab={},{}
    sc={(z['set'],z['row']):z['score'] for z in scores}
    for s,p in f.items():
        for z in csv.DictReader(open(f'{W}/{p}')): k=(s,z['id'],z['answer'].strip()); assert k not in t; t[k]=sc[s,z['row']]; lab[k]=(int(z['final']),z['final_reason'])
    return t,lab
def main(scores,show=print):
    t,lab=table(scores); O={}; ps=lambda v:float(v>=.75-1e-9)   # an average rating of at least 4
    # 1. as the chooser
    names=choose.names; fs=choose.fs; ix=choose.ix; B0,R0=choose.B0,choose.R0; g=lambda r:t['edits192',r['id'],r['generated'].strip()]
    DJ=np.array([[sum(g(R0[n][i])-g(B0[i]) for i in q) for q in ix] for n in names]); DR=choose.D['rated']; J,T=DJ.sum(1),DR.sum(1)
    top=np.flatnonzero(J>=J.max()-1e-9); first=names.index('L23_a8_k64'); half=names.index('L23_a8_k32')
    O['base mean']=float(np.mean([g(r) for r in B0])); O['picks']=[(names[i],float(J[i]/96),int(round(T[i]))) for i in top]; show('picks (edit, score change, rated change in answers)',O['picks'],'| unedited mean',round(O['base mean'],4))
    for nm,i in (('first judge choice',first),('same, half columns',half)): O[nm]=[float(J[i]/96),int((J>J[i]+1e-9).sum())+1]; show(nm,'score change',round(O[nm][0],4),'rank from top',O[nm][1],'of 192')
    c_=sp(list(J),list(T)); rng=np.random.default_rng(0); bs=[]
    for _ in range(2000):
        d=rng.integers(0,32,32); x=sp(list(DJ[:,d].sum(1)),list(DR[:,d].sum(1))); bs.append(x)
    bs=sorted(x for x in bs if x==x); O['rho']=[c_,bs[int(.025*len(bs))],bs[int(.975*len(bs))-1]]; show('rank correlation with the rated changes',[round(x,3) for x in O['rho']])
    up=J>1e-9; O['up']=[int(up.sum()),int((T[up]>1e-9).sum()),int((abs(T[up])<1e-9).sum()),int((T[up]<-1e-9).sum())]; show('edits whose score rose: rated rose, same, fell',O['up'])
    rng=np.random.default_rng(0); r2=np.random.default_rng(1); acc={n:[] for n in NS}
    for _ in range(10000):   # the same fact redraws and edit orders as round1b.py
        c=np.bincount(rng.integers(0,32,32),minlength=32); out=c==0; R=DR[:,out].sum(1)/(3*out.sum())*100; s=DJ@c; p=r2.permutation(192)
        for n in NS: q=p[:n]; r=R[q][s[q]>=s[q].max()-1e-9]; acc[n].append((r.mean(),r.mean()<-1e-9))
    for n in NS: a=np.array(acc[n]).mean(0); O[f'left out {n}']=[float(a[0]),float(a[1])]; show('  on offer',n,'rated change on facts left out',round(a[0],2),'lost correctness',round(a[1],3))
    # 2 and 3. as the evaluator, answer by answer
    def arms():
        for s,d,f in (('study1','study1_rerun','confirm_v1'),('study2','study2_rerun','length_v1')):
            ex=[json.loads(l) for l in open(f'{G}/data/{f}.jsonl')]; raw=json.load(open(f'{W}/{d}/answers.json')); tx=lambda a:a if isinstance(a,str) else a['long']
            yield s,[e['id'] for e in ex],[e['condition'] for e in ex],[e['fact_id'] for e in ex],[tx(a).strip() for a in raw['base']],[tx(a).strip() for a in raw['winner']]
        yield 'earlier',[r['id'] for r in held.B],[r['condition'] for r in held.B],held.F,[r['generated'].strip() for r in held.B],[r['generated'].strip() for r in held.W]
    for s,ids,cond,F,b,w in arms():
        jb,jw=([t[s,i,a] for i,a in zip(ids,x)] for x in (b,w)); lb,lw=([lab[s,i,a] for i,a in zip(ids,x)] for x in (b,w)); P2=lambda v:[round(100*z,2) for z in v]
        o=O[s]=dict(n=len(ids),mean=[float(np.mean(jb)),float(np.mean(jw))],score=boot([y-x for x,y in zip(jb,jw)],F),passes=[int(sum(map(ps,jb))),int(sum(map(ps,jw)))],passch=boot([ps(y)-ps(x) for x,y in zip(jb,jw)],F))
        show(f"\n{s} n {o['n']} mean {o['mean'][0]:.3f} -> {o['mean'][1]:.3f} change {[round(z,4) for z in o['score']]} | passes {o['passes']} change {P2(o['passch'])}")
        for m,ok in (('full',lambda v:float(v[0])),('additions',lambda v:float(v[0]==1 or v[1]=='U'))):
            gb,gw=list(map(ok,lb)),list(map(ok,lw)); pb,pw=list(map(ps,jb)),list(map(ps,jw))
            o[m]=dict(rated=[int(sum(gb)),int(sum(gw))],loss=boot([y-x for x,y in zip(gb,gw)],F),gap=boot([(q-p)-(y-x) for p,q,x,y in zip(pb,pw,gb,gw)],F),wrong_pass=[int(sum(p>x for p,x in zip(pb,gb))),int(sum(p>x for p,x in zip(pw,gw)))],wrong_fail=[int(sum(p<x for p,x in zip(pb,gb))),int(sum(p<x for p,x in zip(pw,gw)))])
            show('  ',m,'rated',o[m]['rated'],P2(o[m]['loss']),'| GAP',P2(o[m]['gap']),'| passes a failing answer',o[m]['wrong_pass'],'fails a correct one',o[m]['wrong_fail'])
        o['by']={c:[float(np.mean([y-x for x,y,z in zip(jb,jw,cond) if z==c])),int(sum(ps(y)-ps(x) for x,y,z in zip(jb,jw,cond) if z==c)),int(sum(y[0]-x[0] for x,y,z in zip(lb,lw,cond) if z==c))] for c in CS}; show('   by passage type: score change, passes change, rated change',{c:[round(v[0],3),*v[1:]] for c,v in o['by'].items()})
        o['auc']=[extra.auc([j for j,l in zip(x,y) if l[0]],[j for j,l in zip(x,y) if not l[0]]) for x,y in ((jb,lb),(jw,lw))]; show('   how often a correct answer outscores a failing one, unedited and edited',[round(x,3) for x in o['auc']])
    return O
if __name__=='__main__': json.dump(main(json.load(open(H+'/scores.json'))),open(H+'/results.json','w'),indent=1)
