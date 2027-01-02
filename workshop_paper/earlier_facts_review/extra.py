# Follow-ups added after the planned analysis was seen.
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rated import *
def final():
    f,w={}, {}
    for r in csv.DictReader(open(os.environ['W']+'/earlier_facts_review/ratings.csv')): f[r['row']]=int(r['final']); w[r['row']]=r['final_reason']
    return f,w
fin,why=final(); look={(z['id'],z['answer']):z['row'] for z in key}; rw=lambda r:look[(r['id'],r['generated'].strip())]; lab=lambda r:fin[rw(r)]; mean=lambda v:sum(v)/len(v)
if __name__=='__main__':
    for c in T:
        for nm,R in (('unedited',B),('edited',W)):
            x=[r for r in R if r['condition']==c]; p=[r['judge_score'] for r in x if lab(r)]; q=[r['judge_score'] for r in x if not lab(r)]; print(c,nm,'judge on correct',len(p),round(mean(p),3) if p else None,'on failing',len(q),round(mean(q),3) if q else None)
    q=lambda R:[r['judge_score'] for r in R if not lab(r)]; p=lambda R:[r['judge_score'] for r in R if lab(r)]; print('ALL correct',round(mean(p(B)),3),round(mean(p(W)),3),'failing',round(mean(q(B)),3),round(mean(q(W)),3))
    ag=lambda r:float(bool(v3(r))==bool(lab(r))); print('agreement change',[round(100*z,2) for z in boot([ag(w)-ag(b) for w,b in zip(W,B)],F)])
    ok=lambda r:float(lab(r) or why[rw(r)]=='U'); print('if additions are allowed',sum(map(ok,B)),sum(map(ok,W)),[round(100*z,2) for z in boot([ok(w)-ok(b) for w,b in zip(W,B)],F)])
    h=lambda r:float(r['judge_score']>.5); print('judge > .5 rule',sum(map(h,B)),sum(map(h,W)),[round(100*z,2) for z in boot([h(w)-h(b) for w,b in zip(W,B)],F)],'agree with rating',round(100*mean([h(r)==lab(r) for r in B]),1),round(100*mean([h(r)==lab(r) for r in W]),1))
    print('same answer text in both',sum(a['generated']==b['generated'] for a,b in zip(W,B)),'judge interval low as share',round(.0713/mean([r['judge_score'] for r in B]),3),'rated share',round(36/125,3))
