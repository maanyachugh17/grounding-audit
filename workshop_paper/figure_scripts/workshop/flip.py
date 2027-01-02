# Checker v3 change for the selected edit and 120 random edits of the same norm, on two fact sets.
import sys,collections
from base import *
sys.path.insert(0,os.environ['S']+'/reanalysis')
import held
fam=('random_direction','random_columns','random_layers','fully_random')
b=[float(held.v3(r)) for r in held.B]; w=[float(held.v3(r)) for r in held.W]
e1=[100*z for z in held.boot([q-p for p,q in zip(b,w)],held.F)]
r1=[100*(sum(float(held.v3(r)) for r in held.load(f'ctrl_{f}_s{s}'))-sum(b))/291 for f in fam for s in range(30)]
a=J('confirm_v1_automated_audit.json')['splits']; t,h=a['test']['correctness'],a['holdout']['correctness']
r2=[50*(x+y) for f in fam for x,y in zip(t['control_effects'][f],h['control_effects'][f])]
e2=[1.60,-1.92,5.13]; assert abs(50*(t['effect']+h['effect'])-e2[0])<.01 and len(r1)==len(r2)==120
rv=J('confirm_v1_primary_result.json'); print(e1,min(r1),max(r1),min(r2),max(r2),sum(x<=e1[0]+1e-9 for x in r1),sum(x<=50*(t['effect']+h['effect'])+1e-9 for x in r2))
import extra
q1=[100*z for z in held.boot([float(extra.lab(w_)-extra.lab(b_)) for w_,b_ in zip(held.W,held.B)],held.F)]; q2=[100*rv['correctness']['effect']]+[100*z for z in rv['correctness']['ci']]; print('rated',q1,q2)
L=[];A=L.append; lo,hi=-18,9.5; W0=6.35
for n,(x0,ti,e,q,r) in enumerate(((0,'A\\enspace 97 earlier facts',e1,q1,r1),(7.45,'B\\enspace 104 new facts (Study 1)',e2,q2,r2))):
    f=lambda v:x0+W0*(v-lo)/(hi-lo); y0=.55; u=.0262
    A(tx(x0,3.3,ti,'t'))
    for v in (-15,-10,-5,0,5): A(ln(f(v),y0,f(v),2.98,'draw=ink,line width=.5pt' if v==0 else 'draw=hair,line width=.45pt')); A(tx(f(v),y0-.07,tk(v),'g,anchor=north'))
    c=collections.Counter(round(x) for x in r)
    for v,k in c.items(): A(rf'\fill[mid] ({f(v-.42):.3f},{y0}) rectangle ({f(v+.42):.3f},{y0+u*k:.3f});')
    A(ln(x0,y0,x0+W0,y0,'draw=gry,line width=.45pt'))
    for y,v,lab_,col,mk in ((2.58,q,'AI reading','acc',ed),(2.0,e,'checker','gry',rc)):
        A(ln(f(v[1]),y,f(v[2]),y,f'draw={col},line width=1.1pt')); L.append(mk(f(v[0]),y)); A(tx(f(v[0]),y+.12,f'\\textbf{{{lab_}}} {sg(v[0])}','s,anchor=south,fill=white'))
    A(tx(f(4.6),1.3,'120 random','g,anchor=west,fill=white')); A(tx(f(4.6),1.03,'edits (checker)','g,anchor=west,fill=white'))
    A(tx(x0+W0/2,-.02,'change in correct answers, points','g,anchor=base'))
save('ws_flip',L,'Generated from runs/arc_v2/gens (checker v3), the ratings of the earlier facts, and the Study 1 reports.')
