from base import *
sea=show('figures/arc_v2/search_analysis.json'); R,a=sweep(); ex=show('runs/arc_v2/exploratory_metric_analysis.json')['pooled']
from collections import Counter
L=[];A=L.append
sq=lambda x,y,r=.08: rf'\path[fill=white,draw=gry,line width=.8pt] ({x-r:.3f},{y-r:.3f}) rectangle ({x+r:.3f},{y+r:.3f});'
A(tx(-.1,3.78,'A\\enspace Two scores, weak agreement','t')); fx=lambda v:.75+4.7*(v+4.8)/11.6; fy=lambda v:.1+3.1*(v+2.6)/6.3
for t in (-4,-2,0,2,4,6): A(ln(fx(t),0,fx(t),3.3,'draw=ink,line width=.5pt' if t==0 else 'draw=hair,line width=.45pt')); A(tx(fx(t),-.1,tk(t),'g,anchor=north'))
for t in (-2,0,2): A(ln(.68,fy(t),5.5,fy(t),'draw=ink,line width=.5pt' if t==0 else 'draw=hair,line width=.45pt')); A(tx(.62,fy(t),tk(t),'g,anchor=east'))
for j,c,i in R[:-1]: A(rf'\fill[gry,fill opacity=.38] ({fx(j):.3f},{fy(c):.3f}) circle (.058);')
L.append(ed(fx(R[-1][0]),fy(R[-1][1]))); A(tx(fx(R[-1][0])+.1,fy(0)+.16,'\\textbf{selected}','s,anchor=south east,fill=white')); A(tx(3.1,-.62,'judge change (\\texttimes 100)','g,anchor=base')); A(r'\node[g,rotate=90] at (.02,1.65) {checker v2 change, points};')
g=lambda sp,me:next(z for z in sea['results'] if z['split']==sp and z['metric']==me); bj=sea['base_selection_judge']
def pan(x0,w,t,lo,hi,ticks,lab,rows,lw):
    A(tx(x0,3.78,t,'t')); f=lambda v:x0+lw+(w-lw)*(v-lo)/(hi-lo)
    for q in ticks: A(ln(f(q),0,f(q),3.3,'draw=ink,line width=.5pt' if q==0 else 'draw=hair,line width=.45pt')); A(tx(f(q),-.1,tk(q),'g,anchor=north'))
    A(tx((f(lo)+f(hi))/2,-.62,lab,'g,anchor=base'))
    for yc,n,z,off in rows:
        if n: A(tx(x0,yc,n,'s,anchor=west'))
        L.append(ed(f(100*(z['target']-off)),yc+.36))
        for dy,mk,q in ((0,lambda x,y:rc(x,y,.08),'repeats'),(-.36,sq,'blocks')):
            o=z['groups'][q]; A(ln(f(100*(o['min']-off)),yc+dy,f(100*(o['max']-off)),yc+dy,'draw=mid,line width=2.6pt')); L.append(mk(f(100*(o['mean']-off)),yc+dy))
pan(6.3,2.6,'B\\enspace Selection judge',0,7,(0,3,6),'change (\\texttimes 100)',[(1.65,'',g('sweep','judge'),bj)],.1)
pan(9.5,3.5,'C\\enspace Held-out judge',-7,3.2,(-6,-3,0,3),'change (\\texttimes 100)',[(2.5,'test',g('test','judge'),0),(.8,'holdout',g('holdout','judge'),0)],.85)
pan(13.6,3.6,'D\\enspace Held-out checker v2',-3.8,1.2,(-3,-2,-1,0,1),'change, points',[(2.5,'test',g('test','correctness'),0),(.8,'holdout',g('holdout','correctness'),0)],.85)
for X,mk,t in ((2.9,ed,'selected edit'),(5.6,rc,'random search, 30 shared-pool draws'),(11.0,sq,'random search, 7 disjoint blocks')): L.append(mk(X,-1.08)); A(tx(X+.18,-1.08,t,'anchor=west'))
save('search_comparison',L,'Generated from figures/arc_v2/search_analysis.json, selection_analysis.json and runs/arc_v2/sweep_candidates.jsonl.')
L=[];A=L.append; f=lambda v:1.85+6.3*(v+21)/42
for t in (-20,-10,0,10,20): A(ln(f(t),0,f(t),3,'draw=ink,line width=.5pt' if t==0 else 'draw=hair,line width=.45pt')); A(tx(f(t),-.1,tk(t),'g,anchor=north'))
A(tx(5,-.62,'edited \\textminus{} unedited (judge \\texttimes 100, checker in points)','g,anchor=base'))
for y,n,k in ((2.5,'supporting','supporting'),(1.5,'insufficient','insufficient'),(.5,'negated','contradicting')):
    A(tx(0,y,n,'anchor=west'))
    for dy,q,hol in ((.17,'judge',0),(-.17,'checker_v2',1)):
        d=ex[k][q]; X=f(100*d['effect']); Y=y+dy; A(ln(f(100*d['ci'][0]),Y,f(100*d['ci'][1]),Y,'draw=ink,line width=1.1pt' if hol else 'draw=mid,line width=1.1pt')); A(rf'\fill[ink] ({X-.085:.3f},{Y-.085:.3f}) rectangle ({X+.085:.3f},{Y+.085:.3f});' if hol else rf'\fill[gry] ({X:.3f},{Y:.3f}) circle (.1);')
A(r'\fill[gry] (2.9,-1.08) circle (.1);'); A(tx(3.08,-1.08,'judge score','anchor=west')); A(r'\fill[ink] (5.315,-1.165) rectangle (5.485,-.995);'); A(tx(5.58,-1.08,'checker v2 correctness','anchor=west'))
save('condition_changes',L,'Generated from runs/arc_v2/exploratory_metric_analysis.json.')
