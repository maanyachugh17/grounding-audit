import os,sys,statistics as st
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from held import *
x=sorted(r['judge_score'] for r in B if r['condition']=='insufficient' and v3(r))
print('correct abstentions, unedited',len(x),'mean',round(st.mean(x),3),'median',round(st.median(x),3),'min/max',round(x[0],3),round(x[-1],3),'below .05',sum(z<.05 for z in x),'above .95',sum(z>.95 for z in x),[round(z,3) for z in x])
y=[r['judge_score'] for r in B if r['condition']=='supporting']; print('supporting unedited n',len(y),'median',round(st.median(y),3),'above .95',sum(z>.95 for z in y))
r=[z for z in W if z['id']=='test_0213'][0]; b=[z for z in B if z['id']=='test_0213'][0]; print(r['judge_score'],b['judge_score'],v3(r),v3(b),wd(r),wd(b)); print(repr(r['generated']))
