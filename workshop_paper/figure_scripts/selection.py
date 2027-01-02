from base import *
L=[];A=L.append; R,a=sweep(); xs,p=1.0,.0485; u=.205; B1,B2=2.95,.92; xe=xs+192*p
A(tx(-.05,4.72,"A\\enspace The judge's favorite is not the checker's",'t'))
for B,ts in ((B1,(-4,0,4)),(B2,(-2,0,2))):
    for v in ts: A(ln(xs-.05,B+u*v,xe+.05,B+u*v,'draw=ink,line width=.5pt' if v==0 else 'draw=hair,line width=.45pt')); A(tx(xs-.12,B+u*v,tk(v),'g,anchor=east'))
for n,(j,c,_) in enumerate(R):
    q=xs+n*p; w=n==191; col='acc' if w else 'mid'
    A(rf'\fill[{col}] ({q:.4f},{B1}) rectangle ({q+p*(1.3 if w else .78):.4f},{B1+u*j:.4f});')
    if c: A(rf'\fill[{"acc" if w else "gry"}] ({q:.4f},{B2}) rectangle ({q+p*.78:.4f},{B2+u*c:.4f});')
xw=xe-p*.35
A(ln(xw,B1-.03,xw,B2,'draw=acc,line width=.6pt,densely dotted')); L.append(ed(xw,B1+u*R[-1][0])); L.append(ed(xw,B2))
A(rf'\node[s,anchor=east,align=right] at ({xw-.17:.3f},{B1+u*R[-1][0]-.02:.3f}) {{\textbf{{selected edit}} {sg(R[-1][0])}}};')
A(rf'\node[s,anchor=west,fill=white] at ({xw+.14:.3f},{B2:.3f}) {{{sg(R[-1][1])}}};')
A(tx(xs,B1+.92,'judge score change','s,anchor=base west')); A(tx(xs,B2+.72,'checker correctness change, same order','s,anchor=base west,fill=white'))
A(tx((xs+xe)/2,-.16,'192 candidate edits, sorted by judge score','g,anchor=base'))
# B
x0=11.75; A(tx(x0-.05,4.72,'B\\enspace On unseen facts the lead does not repeat','t')); lo,hi=-15,10; xa,wa=13.75,3.5; f=lambda v:xa+wa*(v-lo)/(hi-lo)
for v in (-10,-5,0,5,10): A(ln(f(v),.42,f(v),4.38,'draw=ink,line width=.5pt' if v==0 else 'draw=hair,line width=.45pt')); A(tx(f(v),.32,tk(v),'g,anchor=north'))
A(tx(xa+wa/2,-.16,'judge score change (\\texttimes 100)','g,anchor=base'))
mc=a['matched_controls']
for top,sp in ((4.26,'test'),(2.16,'holdout')):
    d=mc[sp]['judge']; A(tx(x0,top,sp+' split','g,anchor=west'))
    y=top-.34; A(tx(x0,y,'\\textbf{selected edit}','s,anchor=west')); ci=[100*z for z in d['target_ci']]; A(ln(f(ci[0]),y,f(ci[1]),y,'draw=acc,line width=1.1pt')); L.append(ed(f(100*d['target_effect']),y))
    for n,(k,lab) in enumerate((('random_direction','random direction'),('random_columns','random columns'),('random_layers','random layers'),('fully_random','fully random'))):
        y=top-.34*(n+2); q=d['families'][k]; A(tx(x0,y,lab,'s,anchor=west')); A(ln(f(100*q['control_min']),y,f(100*q['control_max']),y,'draw=mid,line width=2.6pt')); L.append(rc(f(100*q['control_mean']),y,.07))
save('selection_scores',L,'Generated from runs/arc_v2/sweep_candidates.jsonl and figures/arc_v2/selection_analysis.json.')
