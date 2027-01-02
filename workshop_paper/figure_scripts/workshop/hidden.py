from base import *
c=J('confirm_v1_primary_result.json'); l=J('length_v1_results.json')['results']; L=[];A=L.append; H=3.55; import json,os; r2=json.load(open(os.environ['W']+'/study2_rerun/results.json'))
n=c['correctness']['n_examples']; cnt=lambda d:(round(d['base']*n),round(d['winner']*n)); print('counts reviewed',cnt(c['correctness']),'checker',cnt(c['checker_v3']),'judge',c['judge']['base'],c['judge']['winner'])
# A: slope chart
A(tx(-.1,4.15,'A\\enspace Study 1: percent marked correct','t')); xl,xr=1.55,4.15; f=lambda v:H*(v-32.5)/(41.2-32.5)
for x,s_ in ((xl,'unedited'),(xr,'edited')): A(ln(x,0,x,H,'draw=mid,line width=.6pt')); A(tx(x,-.12,s_,'g,anchor=north'))
sq=rc
from base import dm as ci
for k,lab,mk,st,b in (('checker_v3','checker',sq,'draw=mid,line width=1.1pt',0),('correctness','AI reviewers',lambda x,y:ed(x,y),'draw=acc,line width=1.9pt',1)):
    p,q=(100*c[k][z] for z in ('base','winner')); A(ln(xl,f(p),xr,f(q),st)); L.append(mk(xl,f(p))); L.append(mk(xr,f(q)))
    w=(lambda s_:'\\textbf{'+s_+'}') if b else (lambda s_:s_); cl=',text=acc' if b else ''
    A(tx(xl-.18,f(p),w(f'{p:.1f}'),'s,anchor=east'+cl)); A(tx(xr+.18,f(q),w(f'{q:.1f}')+'\\enspace '+w(lab),'s,anchor=west'+cl))
# B: changes
x0=6.55; A(tx(x0-.05,4.15,'B\\enspace Change with the edit, in both tests','t')); lo,hi=-14,6.5; xa,wa=x0+2.55,4.75; g=lambda v:xa+wa*(v-lo)/(hi-lo)
for v in (-10,-5,0,5): A(ln(g(v),0,g(v),3.66,'draw=ink,line width=.5pt' if v==0 else 'draw=hair,line width=.45pt')); A(tx(g(v),-.12,tk(v),'g,anchor=north'))
A(tx(g(-4),-.72,'points','g,anchor=base'))
def row(y,lab,d,acc,b=False):
    e,ci_=100*d['effect'],[100*z for z in d['ci']]; A(tx(x0+.1,y,('\\textbf{%s}'%lab) if b else lab,'s,anchor=west')); col='acc' if acc else 'gry'
    A(ln(g(ci_[0]),y,g(ci_[1]),y,f'draw={col},line width=1.15pt')); return e
y=3.55
for head,rows in (('Study 1, 104 new facts',(c['judge'],c['checker_v3'],c['correctness'],True)),('Study 2, 144 new facts, 24 tokens',(r2['short judge all'],r2['short checker_v3 all'],l['short'],True)),('Study 2, 128 tokens',(r2['long judge all'],r2['long checker_v3 all'],l['long'],False))):
    A(tx(x0,y,head,'g,anchor=west,fill=white')); y-=.285
    for lab,d,mk,acc in (('judge',rows[0],ci,0),('checker',rows[1],sq,0),('AI reviewers',rows[2],ed,1)): e=row(y,lab,d,acc,bool(acc) and rows[3]); L.append(mk(g(e),y)); y-=.275
    y-=.06
save('ws_hidden_loss',L,'Generated from reports/confirm_v1_primary_result.json and reports/length_v1_results.json, and the scores of the regenerated Study 2 answers.')
