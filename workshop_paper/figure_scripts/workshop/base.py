import json,os,re,subprocess
G=os.environ['G']; MM='origin/research/metric-mechanism'
J=lambda f:json.load(open(G+'/reports/'+f))
show=lambda f:json.loads(subprocess.run(['git','-C',G,'show',MM+':'+f],capture_output=True,text=True,check=True).stdout)
PRE=r'''\documentclass[10pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{textcomp}
\usepackage[scaled=.92]{helvet}
\renewcommand{\familydefault}{\sfdefault}
\usepackage{tikz}
\usetikzlibrary{arrows.meta}
\definecolor{ink}{HTML}{20242C}
\definecolor{gry}{HTML}{6A707B}
\definecolor{mid}{HTML}{A9AEB8}
\definecolor{hair}{HTML}{DADDE3}
\definecolor{wash}{HTML}{F4F5F8}
\definecolor{acc}{HTML}{3347C4}
\definecolor{tint}{HTML}{DCE1F8}
\begin{document}
\begin{tikzpicture}[x=1cm,y=1cm,
  every node/.style={font=\fontsize{7.6}{9}\selectfont,text=ink,inner sep=1pt},
  s/.style={font=\fontsize{6.8}{8}\selectfont},
  g/.style={font=\fontsize{6.8}{8}\selectfont,text=gry},
  t/.style={font=\fontsize{8.2}{9.5}\selectfont\bfseries,anchor=base west}]
'''
END='\n\\end{tikzpicture}\n\\end{document}\n'
def save(name,L,src): open(name+'.tex','w').write('% '+src+'\n'+PRE+'\n'.join(L)+END)
def sg(v,d=2): return f'+{v:.{d}f}' if round(v,d)>0 else rf'\textminus{abs(v):.{d}f}' if round(v,d)<0 else f'{0:.{d}f}'
sg=(lambda f:(lambda v,d=2:f(v,d).replace(r'\textminus',r'\textminus{}')))(sg)
tk=lambda v:'0' if v==0 else sg(v,0)
# marks: unedited hollow, edited solid, rescued half and half, random grey square
def un(x,y,r=.095): return rf'\path[fill=white,draw=ink,line width=.85pt] ({x:.3f},{y:.3f}) circle ({r});'
def ed(x,y,r=.105): return rf'\fill[acc] ({x:.3f},{y:.3f}) circle ({r});'
def rs(x,y,r=.105): return rf'\fill[white] ({x:.3f},{y:.3f}) circle ({r});\fill[acc] ({x:.3f},{y-r:.3f}) arc (-90:90:{r})--cycle;\draw[ink,line width=.75pt] ({x:.3f},{y:.3f}) circle ({r});'
def rc(x,y,r=.085): return rf'\fill[gry] ({x-r:.3f},{y-r:.3f}) rectangle ({x+r:.3f},{y+r:.3f});'
def dm(x,y,r=.118): return rf'\path[fill=white,draw=gry,line width=.95pt] ({x-r:.3f},{y:.3f})--({x:.3f},{y+r:.3f})--({x+r:.3f},{y:.3f})--({x:.3f},{y-r:.3f})--cycle;'
def ln(x0,y0,x1,y1,st='draw=hair,line width=.5pt'): return rf'\path[{st}] ({x0:.3f},{y0:.3f})--({x1:.3f},{y1:.3f});'
def tx(x,y,s,st=''): return rf'\node[{st}] at ({x:.3f},{y:.3f}) {{{s}}};'
def columns(x,y,w,h,n,sel):
    """One arrow per weight column: its part along u. Selected columns are turned around and drawn longer."""
    o=[];d=w/n
    for i in range(n):
        c=x-w/2+d*(i+.5)
        o.append(rf'\draw[-{{Latex[length=1.15mm,width=.95mm]}},acc,line width=1pt] ({c:.3f},{y+.08:.3f})--({c:.3f},{y-h:.3f});' if i in sel else rf'\draw[-{{Latex[length=.9mm,width=.75mm]}},mid,line width=.6pt] ({c:.3f},{y:.3f})--({c:.3f},{y+.24:.3f});')
    return o
def sweep():
    R=[json.loads(l) for l in open(G+'/runs/arc_v2/sweep_candidates.jsonl')]; a=show('figures/arc_v2/selection_analysis.json'); b=a['selection_base']
    r=sorted(((100*(q['judge']-b['judge']),100*(q['correct']-b['checker_v2']),q['id']) for q in R)); assert len(r)==192 and r[-1][2]==a['judge_winner']['id']=='L23_a8_k64'
    return r,a
