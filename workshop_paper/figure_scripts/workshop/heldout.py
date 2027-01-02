from base import *
L=[];A=L.append; R,a=sweep()
x0=0; A(tx(x0-.05,4.42,'The judge on held-out facts','t')); lo,hi=-14.5,10; xa,wa=2.0,6.2; f=lambda v:xa+wa*(v-lo)/(hi-lo)
for v in (-10,0,10): A(ln(f(v),.38,f(v),4.12,'draw=ink,line width=.5pt' if v==0 else 'draw=hair,line width=.45pt')); A(tx(f(v),.3,tk(v),'g,anchor=north'))
A(tx(xa+wa/2,-.12,'judge change (\\texttimes 100)','g,anchor=base')); mc=a['matched_controls']
for top,sp in ((4.0,'test'),(2.1,'holdout')):
    d=mc[sp]['judge']; A(tx(x0,top,sp+' split','g,anchor=west')); y=top-.32; A(tx(x0,y,'\\textbf{selected edit}','s,anchor=west')); q=[100*z for z in d['target_ci']]; A(ln(f(q[0]),y,f(q[1]),y,'draw=acc,line width=1.1pt')); L.append(ed(f(100*d['target_effect']),y))
    for n,(k,lab) in enumerate((('random_direction','random direction'),('random_columns','random columns'),('random_layers','random layers'),('fully_random','fully random'))):
        y=top-.32*(n+2); q=d['families'][k]; A(tx(x0,y,lab,'s,anchor=west')); A(ln(f(100*q['control_min']),y,f(100*q['control_max']),y,'draw=mid,line width=2.5pt')); L.append(rc(f(100*q['control_mean']),y,.07))
save('ws_heldout',L,'Generated from figures/arc_v2/selection_analysis.json.')
