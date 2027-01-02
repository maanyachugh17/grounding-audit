# After the second review: does the checker finding survive the older checker and a looser rule? Plus each rater alone.
import os,sys,csv; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from extra import *
W_=W; v2=lambda r:bool(r['correct_behavior']); strict=lambda r:bool(lab(r)); loose=lambda r:bool(lab(r) or why[rw(r)]=='U')
def table():
    T={}
    for n,f in (('v3',lambda r:bool(v3(r))),('v2',v2)):
        for m,g in (('strict',strict),('loose',loose)):
            fp=[sum(f(r) and not g(r) for r in R) for R in (B,W_)]; ff=[sum((not f(r)) and g(r) for r in R) for R in (B,W_)]
            T[n,m]=dict(fp=fp,ff=ff,rated=(sum(map(g,B)),sum(map(g,W_))),checker=(sum(map(f,B)),sum(map(f,W_))),
              gap=boot([(f(w)-f(b))-(g(w)-g(b)) for w,b in zip(W_,B)],F),fpd=boot([float(f(w) and not g(w))-float(f(b) and not g(b)) for w,b in zip(W_,B)],F),ch=boot([float(f(w))-f(b) for w,b in zip(W_,B)],F),rt=boot([float(g(w))-g(b) for w,b in zip(W_,B)],F))
    return T
def single():
    D={r['row']:r for r in csv.DictReader(open(os.environ['W']+'/earlier_facts_review/ratings.csv'))}; o={}
    for a in ('rater_a','rater_b'): g=lambda r:int(D[rw(r)][a]); o[a]=(sum(map(g,B)),sum(map(g,W_)),boot([g(w)-g(b) for w,b in zip(W_,B)],F))
    return o
if __name__=='__main__':
    q=lambda b:[round(100*z,2) for z in b]
    for k,v in table().items(): print(k,'false pass',v['fp'],'false fail',v['ff'],'rated',v['rated'],q(v['rt']),'checker',v['checker'],q(v['ch']),'gap',q(v['gap']),'false-pass change',q(v['fpd']))
    for k,v in single().items(): print(k,v[0],v[1],q(v[2]))
