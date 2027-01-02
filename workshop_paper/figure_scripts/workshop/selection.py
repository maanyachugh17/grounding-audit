import os,sys; sys.path.insert(0,os.environ['S']+'/reanalysis'); import extra192 as e2, random as rd
from base import *
L=[];A=L.append; R,a=sweep(); O=e2.run(e2.L2,lambda *z:None)['v']; J_={n:100*O['judge'][n]/96 for n in e2.names}; Y_=O['rated']; w='L23_a8_k64'; s2='L23_a8_k32'
assert abs(J_[w]-R[-1][0])<.01 and Y_[w]==-5 and Y_[s2]==-6
xa_,wa_=.95,6.35; X=lambda v:xa_+wa_*(v+4.9)/(6.9+4.9); Yv=lambda v:.38+3.45*(v+6.9)/(6.9+6.0)
A(tx(-.1,4.42,"A\\enspace The judge's favorite is near the bottom",'t'))
for v in (-4,-2,0,2,4,6): A(ln(X(v),.38,X(v),3.95,'draw=ink,line width=.5pt' if v==0 else 'draw=hair,line width=.45pt')); A(tx(X(v),.3,tk(v),'g,anchor=north'))
for v in (-6,-3,0,3): A(ln(xa_,Yv(v),xa_+wa_,Yv(v),'draw=ink,line width=.5pt' if v==0 else 'draw=hair,line width=.45pt')); A(tx(xa_-.08,Yv(v),tk(v),'g,anchor=east'))
q=rd.Random(3)
for n in e2.names:
    if n not in (w,s2): A(rf'\fill[mid,draw=white,line width=.2pt] ({X(J_[n]):.3f},{Yv(Y_[n]+q.uniform(-.24,.24)):.3f}) circle (.062);')
L.append(ed(X(J_[w]),Yv(-5))); L.append(ed(X(J_[s2]),Yv(-6),.08))
A(tx(X(J_[w])-.15,Yv(-5)+.03,'\\textbf{chosen edit}','s,anchor=east,fill=white')); A(tx(X(J_[s2])-.13,Yv(-6),'same edit, half the columns','s,anchor=east,fill=white'))
A(tx(xa_+.06,3.99,'change in correct answers out of 96, by full AI reading','g,anchor=south west')); A(tx(xa_+wa_/2,-.12,'judge change (\\texttimes 100)','g,anchor=base'))
# panel B: the choice of each score as more edits are on offer, on facts left out
import math
b=json.load(open(os.environ['W']+'/earlier_facts_review/round1b_results.json')); NS=(1,2,5,10,20,50,100,192); b2=json.load(open(os.environ['W']+'/earlier_facts_review/round2_results.json'))
A(tx(8.4,4.42,"B\\enspace Two edits spoil the judge's choice",'t')); xa,wa=9.0,3.75; f=lambda n:xa+wa*math.log(n)/math.log(192); g=lambda v:.38+3.45*(v+3.6)/(2.8+3.6)
for v in (-3,-2,-1,0,1,2): A(ln(xa,g(v),xa+wa,g(v),'draw=ink,line width=.5pt' if v==0 else 'draw=hair,line width=.45pt')); A(tx(xa-.08,g(v),tk(v),'g,anchor=east'))
for n in (1,5,20,50,192): A(tx(f(n),.3,str(n),'g,anchor=north'))
A(tx(xa+.02,3.99,'rated change on facts left out, points','g,anchor=south west')); A(tx(xa+wa/2,-.12,'edits on offer','g,anchor=base'))
for k,st,mk,lab in (('v3','draw=mid,line width=.9pt',lambda x,y:rc(x,y,.055).replace('gry','mid'),'checker v3'),('v2','draw=gry,line width=.9pt',lambda x,y:rc(x,y,.06),'checker v2'),('judge','draw=acc,line width=1.3pt',lambda x,y:ed(x,y,.075),'\\textbf{judge}')):
    q=[(f(n),g(b[f'A2|{k}|{n}'][0])) for n in NS]; A(rf'\path[{st}] '+'--'.join(f'({x:.3f},{y:.3f})' for x,y in q)+';'); L.extend(mk(x,y) for x,y in q); A(tx(q[-1][0]+.12,q[-1][1],lab,'s,anchor=west'))
q=[(f(int(n)),g(v[0])) for n,v in b2.items()]; A(r'\path[draw=acc,line width=.9pt,dash pattern=on 2.2pt off 1.6pt] '+'--'.join(f'({x:.3f},{y:.3f})' for x,y in q)+';'); A(tx(q[-1][0]+.12,q[-1][1]-.05,'judge without them','s,anchor=west'))
save('ws_selection',L,'Generated from runs/arc_v2/gens/sweep, the ratings of all 192 edits, and earlier_facts_review/round1b_results.json.')
