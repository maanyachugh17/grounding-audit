from base import *
L=[];A=L.append
c=J('confirm_v1_primary_result.json')['correctness']; l=J('length_v1_results.json')['results']['short']; e=J('eos_v1_results.json')['reject']['prob']; r=J('rescue_v1_results.json')['results']['rescue_minus_edit']
m=J('match_v1_results.json')['results']['generic']['rescue_minus_control']; k=J('cross_match_v1_results.json')['results']['generic']['rescue_minus_control']; x=J('cross_v1_combined.json'); t=J('trajectory_v1_results.json')['results']['primary']
x0,cw=5.15,1.54; X=lambda i:x0+cw*(i-.5); x1=x0+8*cw
yc=lambda v:3.72+.078*v; ys=lambda v:2.50+.0135*v
for i in (1,3,5,7): A(rf'\fill[wash] ({x0+cw*(i-1):.3f},.62) rectangle ({x0+cw*i:.3f},5.28);')
# left: selection
r192,_=sweep()
A(tx(0,6.04,'Choose by judge score','t'))
A(tx(0,5.55,'192 edits, ranked by score','g,anchor=base west'))
B=4.22
for n,(j,_c,_i) in enumerate(r192):
    a=.02+n*.0196; w=n==191; A(rf'\fill[{"acc" if w else "mid"}] ({a:.4f},{B:.3f}) rectangle ({a+(.05 if w else .0155):.4f},{B+.165*j:.3f});')
A(tx(3.66,B+.90,'top score','s,anchor=east'))
A(ln(3.76,B-.06,.15,2.98,'draw=mid,line width=.4pt')); A(ln(3.80,B-.06,3.85,2.98,'draw=mid,line width=.4pt'))
L+=columns(2.0,2.52,3.7,.42,17,(3,8,9,14)); A(ln(.15,2.52,3.85,2.52,'draw=ink,line width=.5pt'))
A(tx(0,1.66,'the edit flips 64 weight columns',"s,anchor=base west")); A(tx(0,1.36,'along one direction','s,anchor=base west'))
# freeze line
A(ln(4.13,.0,4.13,6.2,'draw=ink,line width=1.1pt')); A(r'\node[s,rotate=90,fill=white,inner sep=2pt] at (4.13,3.55) {edit frozen};')
# right: studies
A(tx(x0,6.04,'Test it, one registered study at a time','t'))
for a,b,s_ in ((1,5,'Qwen2.5-0.5B'),(6,7,'Qwen3.5-0.8B'),(8,8,'both')):
    p,q=x0+cw*(a-1)+.06,x0+cw*b-.06; A(ln(p,5.62,q,5.62,'draw=ink,line width=.7pt')); A(tx((p+q)/2,5.62,s_,'s,fill=white,inner xsep=3pt'))
for i in range(1,9): A(tx(X(i),5.36-.02,f'Study {i}','font=\\fontsize{7.6}{9}\\selectfont\\bfseries,anchor=north'))
for f,ts in ((yc,(-10,0,10)),(ys,(-50,0))):
    for v in ts: A(ln(x0,f(v),x1-cw,f(v),'draw=ink,line width=.55pt' if v==0 else 'draw=hair,line width=.45pt')); A(tx(x0-.06,f(v),tk(v),'g,anchor=east'))
A(r'\node[g,rotate=90,align=center] at (4.52,3.72) {correct (pts)};'); A(r'\node[g,rotate=90,align=center] at (4.52,2.16) {stop (pts)};')
def pt(i,f,v,ci,mk,dx=0,side=1):
    a=X(i)+dx; A(ln(a,f(0),a,f(v),'draw=acc,line width=1.6pt,opacity=.45'))
    if ci: A(ln(a,f(ci[0]),a,f(ci[1]),'draw=acc,line width=.9pt'))
    L.append(mk(a,f(v))); end=(max(ci) if v>0 else min(ci)) if ci else v; end=f(end); end=max(end,f(v)+.1) if v>0 else min(end,f(v)-.1)
    A(tx(a,end+(.07 if v>0 else -.07),sg(v),'s,anchor='+('south' if v>0 else 'north')))
P=lambda d:(100*d['effect'],[100*z for z in d['ci']])
v,ci=P(c); pt(1,yc,v,ci,ed)
v,ci=P(l); pt(2,yc,v,ci,ed)
v,ci=P(e); pt(3,ys,v,ci,ed)
v,ci=P(r); pt(4,yc,v,ci,rs)
pt(5,yc,100*m,None,rs)
v,ci=P(x['rescue']['rescue_minus_edit']); pt(6,yc,v,ci,rs)
v,ci=P(x['eos']['reject']['prob']); pt(6,ys,v,ci,ed)
pt(7,yc,100*k,None,rs)
A(rf'\node[s,align=center] at ({X(8):.3f},3.72) {{AUROC gap\\{sg(t["delta"],3)}\\\textcolor{{gry}}{{[{sg(t["ci"][0],3)},}}\\\textcolor{{gry}}{{{sg(t["ci"][1],3)}]}}}};')
for i,s_ in enumerate(('edit harms','still harms\\\\when short','stops far\\\\less often','rescue helps\\\\a little','beats\\\\random cuts','\\textbf{joint test}\\\\\\textbf{failed}','beats\\\\random cuts','inconclusive'),1):
    A(rf'\node[s,align=center,anchor=north] at ({X(i):.3f},1.27) {{{s_}}};')
# facts
y,h=.16,.30
def band(a,b,s_,st): A(rf'\path[{st}] ({a:.3f},{y}) rectangle ({b:.3f},{y+h}); \node[s] at ({(a+b)/2:.3f},{y+h/2}) {{{s_}}};')
band(0,3.85,'32 facts for choosing','fill=hair'); band(x0+.05,x0+cw-.05,'104 new facts','fill=tint,draw=acc,line width=.6pt'); band(x0+cw+.05,x0+2*cw-.05,'144 new facts','fill=tint,draw=acc,line width=.6pt')
band(x0+2*cw+.05,x1-.05,'the same 144 facts, used again in every later study','fill=white,draw=acc,line width=.6pt,densely dashed')
save('overview',L,'Generated from the committed result files of Studies 1 to 8 and runs/arc_v2/sweep_candidates.jsonl.')
