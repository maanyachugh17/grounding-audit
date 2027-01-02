from base import *
c=J('confirm_v1_primary_result.json'); a=J('confirm_v1_automated_audit.json')['splits']; L=[];A=L.append
def auto(k,m):
    h=[a[s]['by_condition'][k][m] for s in ('test','holdout')]; assert h[0]['n_examples']==h[1]['n_examples']==52; return 50*(h[0]['effect']+h[1]['effect'])
P=[(t,s,100*c['by_condition'][k]['effect'],auto(k,'correctness'),auto(k,'judge')) for k,t,s in (('supporting','Supporting','passage states the answer'),('insufficient','Insufficient','passage lacks the answer'),('contradicting','Negated','passage rules out one value'))]
P.append(('Average','all 312 prompts',100*c['correctness']['effect'],100*c['checker_v3']['effect'],100*c['judge']['effect']))
for i in (2,3,4): assert abs(sum(p[i] for p in P[:3])/3-P[3][i])<1e-6
x0,w,gap,H=1.55,2.72,.42,1.62; f=lambda o,v:o+w*(v+19)/38
A(rf'\fill[wash] ({x0+3*(w+gap)-.16:.2f},-.5) rectangle ({x0+4*w+3*gap+.12:.2f},{H+1.02:.2f});')
Y=(1.25,.75,.25)
for y,n,mk in zip(Y,('\\textbf{reviewers}','checker','judge'),(ed,rc,dm)): A(tx(.28,y,n,'s,anchor=west')); A(mk(.1,y))
for i,(t,s_,*v) in enumerate(P):
    o=x0+i*(w+gap); A(tx(o,H+.62,t,'t')); A(tx(o,H+.27,s_,'g,anchor=base west'))
    for g in (-10,0,10): A(ln(f(o,g),0,f(o,g),H-.05,'draw=ink,line width=.5pt' if g==0 else 'draw=hair,line width=.45pt')); A(tx(f(o,g),-.1,tk(g),'g,anchor=north'))
    for y,z,mk,cl in zip(Y,v,(ed,rc,dm),('acc','mid','mid')):
        z=0 if abs(z)<1e-9 else z; A(ln(f(o,0),y,f(o,z),y,f'draw={cl},line width=1.9pt')); A(mk(f(o,z),y))
        left=z<0; r='' if y<1.2 else '\\textbf{'; A(tx(f(o,z)+(-.15 if left else .15),y,(r+sg(z,1)+'}') if r else ('0' if z==0 else sg(z,1)),'s,anchor='+('east' if left else 'west')+(',text=acc' if r else '')))
A(tx(x0+1.5*w+gap,-.62,'edited minus unedited, points (judge \\texttimes 100)','g,anchor=base'))
save('ws_where',L,'Generated from reports/confirm_v1_primary_result.json and reports/confirm_v1_automated_audit.json. Automated scores by passage type are the mean of two halves of 52 facts.')
