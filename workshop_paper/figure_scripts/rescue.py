from base import *
L=[];A=L.append
m=J('match_v1_results.json')['results']; r=J('rescue_v1_results.json')['results']
acc=dict(base=100*r['rescue_minus_base']['from_accuracy'],edit=100*m['edit'],cut=100*m['generic']['expected_accuracy'],rescue=100*m['rescue'])
assert abs(acc['edit']-100*r['rescue_minus_edit']['from_accuracy'])<1e-9 and abs(acc['rescue']-100*r['rescue_minus_edit']['to_accuracy'])<1e-9
xs,xw,xt,p,w=2.75,4.35,5.75,.385,.315
for X,s_ in ((xs,'\\strut who decides\\\\\\strut when to stop'),(xw,'\\strut who picks\\\\\\strut the words')): A(rf'\node[g,align=center,anchor=south] at ({X},3.52) {{{s_}}};')
A(rf'\node[g,anchor=south west,align=left] at ({xt-w/2-.03:.3f},3.52) {{\strut one answer, token by token\\\strut (schematic)}};')
xa,wa=12.85,3.6; f=lambda v:xa+wa*v/50
A(rf'\node[g,anchor=south west,align=left] at ({xa-.03},3.52) {{\strut correct answers,\\\strut \% of 432 prompts}};')
for v in (0,25,50): A(ln(f(v),.22,f(v),3.42,'draw=ink,line width=.5pt' if v==0 else 'draw=hair,line width=.45pt')); A(tx(f(v),.10,str(v),'g,anchor=north'))
rows=(('Unedited','base',3.02,'base','base',6),('Edited','edit',2.20,'edit','edit',13),('Rescued','rescue',1.38,'base','edit',6),('Random cut','cut',.56,'rand','edit',3))
A(rf'\fill[wash] (-.1,{1.38-.40:.2f}) rectangle (17.1,{1.38+.41:.2f});'); 
for v in (0,25,50): A(ln(f(v),.98,f(v),1.79,'draw=ink,line width=.5pt' if v==0 else 'draw=hair,line width=.45pt'))
for name,k,y,who,wr,n in rows:
    A(tx(0,y,f'\\textbf{{{name}}}','anchor=west,font=\\fontsize{8.2}{9.5}\\selectfont'))
    L.append({'base':un,'edit':ed,'rand':rc}[who](xs,y)); L.append({'base':un,'edit':ed}[wr](xw,y))
    sc={'base':'ink','edit':'acc','rand':'gry'}[who]
    for i in range(n):
        a=xt+p*i; extra=i>=6
        st='fill=white,draw=ink,line width=.7pt' if wr=='base' else 'fill=acc!45!white,draw=acc,line width=.7pt' if extra else 'fill=tint,draw=acc,line width=.7pt'
        A(rf'\path[{st}] ({a-w/2:.3f},{y-.17:.3f}) rectangle ({a+w/2:.3f},{y+.11:.3f});')
        if who!='rand': A(rf'\fill[{sc}] ({a:.3f},{y+.235:.3f}) circle (.036);')
    z=xt+p*(n-.5); A(ln(z,y-.27,z,y+.31,f'draw={sc},line width=2pt'))
    note=dict(base='',edit='adds more text',rescue='unedited model ends it here',cut='length drawn from the rescued answers')[k]
    if note: A(tx(z+.14,y-.03,note,'s,anchor=west'))
    v=acc[k]; mk=dict(base=un,edit=ed,rescue=rs,cut=rc)[k]; A(ln(f(0),y,f(v),y,f'draw={"gry" if k in ("base","cut") else "acc"},line width=1.6pt,opacity=.45')); L.append(mk(f(v),y)); A(tx(f(v)+.17,y,f'{v:.1f}','anchor=west,fill='+('wash' if k=='rescue' else 'white')))
save('rescue_rule',L,'Token strips are schematic. Percentages come from reports/rescue_v1_results.json and reports/match_v1_results.json.')
