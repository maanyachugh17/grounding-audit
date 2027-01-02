from base import *
c=J('confirm_v1_primary_result.json'); e=J('eos_v1_results.json'); x=J('cross_v1_combined.json')['eos']; m=J('match_v1_results.json')['results']['generic']['by_condition']; k=J('cross_match_v1_results.json')['results']['generic']['by_condition']
L=[];A=L.append;H=3.3
def axis(x0,w,lo,hi,ticks,lab,H=H):
    f=lambda v:x0+w*(v-lo)/(hi-lo)
    for t in ticks: A(ln(f(t),0,f(t),H,'draw=ink,line width=.5pt' if t==0 else 'draw=hair,line width=.45pt')); A(tx(f(t),-.10,tk(t) if lo<0 else str(t),'g,anchor=north'))
    A(tx(x0+w/2,-.62,lab,'g,anchor=base')); return f
# A
A(tx(0,3.78,'A\\enspace Automated scores miss the loss','t')); f=axis(2.05,2.95,-12,6.5,(-10,-5,0,5),'edited \\textminus{} unedited, points')
for y,a,b,d,col in ((2.75,'judge','automated',c['judge'],'gry'),(1.70,'checker v3','automated',c['checker_v3'],'gry'),(.62,'\\textbf{correctness}','reviewed answers',c['correctness'],'acc')):
    A(tx(0,y+.04,a,'anchor=base west')); A(tx(0,y-.28,b,'g,anchor=base west')); q=100*d['effect']
    A(ln(f(100*d['ci'][0]),y,f(100*d['ci'][1]),y,f'draw={col},line width=1.1pt')); A(rf'\fill[{col}] ({f(q):.3f},{y}) circle (.105);'); A(tx(f(q),y+.15,sg(q),f's,anchor=south,fill=white'+(',text=acc,font=\\fontsize{7.6}{9}\\selectfont\\bfseries' if col=='acc' else '')))
# B
b0=5.75; A(tx(b0,3.78,'B\\enspace Stopping after fixed text','t')); f=axis(b0+1.75,3.35,0,100,(0,50,100),'chance the next token ends the answer, \\%')
for top,lab,D in ((3.12,'Qwen2.5-0.5B',e),(1.42,'Qwen3.5-0.8B',x)):
    A(tx(b0,top,lab,'g,anchor=west'))
    for i,(l,a) in enumerate((('rejection','reject'),('uncertainty','uncertain'),('supported','support'))):
        y=top-.36-.36*i; b,w=(100*D[a]['prob'][q] for q in ('base','winner')); A(tx(b0+.12,y,l,'anchor=west')); A(ln(f(b),y,f(w),y,'draw=acc,line width=1.8pt,opacity=.45')); L.append(un(f(b),y)); L.append(ed(f(w),y))
        if D is x and a=='reject': A(tx(f(w)+.17,y,f'{sg(100*D[a]["prob"]["effect"])}, \\textbf{{reversed}}','s,anchor=west,fill=white'))
# C
c0=11.75; A(tx(c0,3.78,'C\\enspace Rescue against random cuts','t')); f=axis(c0+1.8,3.4,0,100,(0,50,100),'correct answers, \\%')
for top,lab,rows in ((3.12,'Qwen2.5-0.5B',(('negated',m['contradicting']),('supporting',m['supporting']))),(1.42,'Qwen3.5-0.8B',(('insufficient',k['insufficient']),('supporting',k['supporting'])))):
    A(tx(c0,top,lab,'g,anchor=west'))
    for i,(l,d) in enumerate(rows):
        y=top-.42-.55*i; A(tx(c0+.12,y,l,'anchor=west')); v=[100*d[q] for q in ('edit','control','rescue')]; A(ln(f(min(v)),y,f(max(v)),y,'draw=hair,line width=1.8pt'))
        for dy,mk,q in ((.15,ed,'edit'),(0,rc,'control'),(-.15,rs,'rescue')): L.append(mk(f(100*d[q]),y+dy))
for X,mk,s_ in ((4.7,un,'unedited'),(6.75,ed,'edited'),(8.5,rs,'rescued'),(10.35,rc,'random cut (expected)')): L.append(mk(X,-1.08)); A(tx(X+.18,-1.08,s_,'anchor=west'))
save('registered_results',L,'Generated from the committed result files of Studies 1, 3, 5, 6 and 7.')
