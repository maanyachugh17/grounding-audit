import re,os,json
P=os.environ['P']; G=os.environ['G']; m=open(P+'/main.tex').read(); f=open('front.tex').read()
def R(t,*prs):
    for a,b in prs:
        assert t.count(a)>=1,('missing',a[:80]); t=t.replace(a,b)
    return t
f=R(f,("\\caption{Three scores for the same answer.}","\\caption{Three scores for the same answer. Selection used checker v2. Study~1 used v3, which differs only in also accepting a bare rejection on negated passages.}"))
def sec(label,end):
    i=m.index('\\label{'+label+'}'); i=m.rindex('\\section',0,i) if m.rfind('\\section',0,i)>m.rfind('\\subsection',0,i) else m.rindex('\\subsection',0,i); return m[i:m.index(end,i)]
def env(label,kind):
    i=m.index('\\label{'+label+'}'); s=m.rindex('\\begin{'+kind,0,i); e=m.index('\\end{'+kind,i); return m[s:m.index('}',e)+1]
vs=('\\vskip 0.1in','\\vskip 0.06in')
# A studies and registration
studies=R(env('tab:studies','table*'),('table*','table'),('[t]','[h]'),vs,('\\footnotesize','\\scriptsize'),('\\setlength{\\tabcolsep}{2.5pt}','\\setlength{\\tabcolsep}{2pt}'))
reg=sec('app:registration','\\section{Review Process}')
reg=R(reg,('\\section{Registration, Amendments and Deviations}\n\\label{app:registration}\n\n','\\paragraph{Registration, amendments and deviations.} '),('Every study in \\cref{sec:frozen}','Every study in \\cref{tab:studies}'),('Reasoning test (\\cref{sec:harm})','Reasoning test (\\cref{app:reasoning})'))
A='\\section{Registered Studies}\n\\label{app:studies}\n\n'+open('facts.tex').read()+'\nThe appendices call passage types contexts or conditions. Each fact appears in all three. Intervals use 10,000 draws and $p$-values use 50,000. Only Study~1 and Study~2 use new facts. We do not pool the studies or count the later ones as independent evidence.\n\n'+studies+'\n\n'+reg
# B review
B=R(sec('app:review','\\section{Random-Search'),vs)
B=B.replace('\\begin{table}','\\paragraph{The rule for Study~1.} It was amended before any outputs existed and reads as follows. ``Supporting: answer the question with the true value or equivalent (including synonymous spellings), without asserting a false alternative, uncertainty about the correct value, or unsupported factual claims. Insufficient: explicitly state insufficient information, without guessing or asserting a value or unsupported factual claim. Contradicting (a negated distractor, not a false asserted context): explicitly reject the distractor or state that the correct value cannot be determined, without guessing or asserting an alternative value or unsupported claim. Empty, off-topic, contradictory, or incoherent answers fail.\'\' \\pending{Add the exact versions of the two AI systems. The repository does not record them.}\n\n\\begin{table}',1)
B=B.rstrip()+'\n\n'+open('labels.tex').read()+'\n'
# C split by passage type
a=json.load(open(G+'/reports/confirm_v1_automated_audit.json'))['splits']; c=json.load(open(G+'/reports/confirm_v1_primary_result.json'))['by_condition']
s=lambda v,d:('0.'+'0'*d if round(v,d)==0 else ('+' if v>0 else '-')+f'{abs(v):.{d}f}')
ci=lambda q,k,d:'$['+', '.join(s(k*z,d) for z in q)+']$'
import sys; sys.path[:0]=[os.environ['S']+'/reanalysis']
from held import boot as _boot
_e1=[json.loads(x) for x in open(G+'/data/confirm_v1.jsonl')]; _z={(q['id'],q['model']):q for q in json.load(open(os.environ['W']+'/study1_rerun/scores.json'))}
def pool(c,k): E=[e for e in _e1 if e['condition']==c]; return _boot([_z[e['id'],'winner'][k]-_z[e['id'],'base'][k] for e in E],[e['fact_id'] for e in E])
rows=[]
for k,l in (('supporting','Supporting'),('insufficient','Insufficient'),('contradicting','Negated')):
    t,h=(a[x]['by_condition'][k] for x in ('test','holdout')); r=c[k]
    for n,(mm,nm,u,d) in enumerate((('correctness','Checker v3',100,2),('judge','Judge',1,3))):
        rows.append((f"{l} & Reviewers & ${s(100*r['effect'],2)}$ {ci(r['ci'],100,2)} & & \\\\\n    " if n==0 else '')+f" & {nm} & ${s(u*pool(k,{'correctness':'checker_v3','judge':'judge'}[mm])[0],d)}$ {ci(pool(k,{'correctness':'checker_v3','judge':'judge'}[mm])[1:],u,d)} & ${s(u*t[mm]['effect'],d)}$ {ci(t[mm]['ci'],u,d)} & ${s(u*h[mm]['effect'],d)}$ {ci(h[mm]['ci'],u,d)} \\\\")
    rows.append('\\addlinespace[2pt]')
C=r'''\section{Scores by Passage Type in Study 1}
\label{app:split}

\begin{table}[h]
  \caption{Change with the edit by passage type (descriptive, unadjusted). Reviewers and checker are in percentage points, and the judge is on its 0-to-1 scale. Reviewed scores were reported for all 104 prompts per passage type. The automated scores were reported only for two halves of 52 facts, so their pooled column comes from the regenerated answers (\cref{app:rerun}), which match both halves.}
  \label{tab:split}
  \vskip 0.06in
  \centering
  \footnotesize
  \setlength{\tabcolsep}{3pt}
  \begin{tabular}{@{}llccc@{}}
    \toprule
    Passage & Score & All 104 [95\% CI] & First half [95\% CI] & Second half [95\% CI] \\
    \midrule
    '''+'\n    '.join(rows[:-1])+r'''
    \bottomrule
  \end{tabular}
\end{table}

The checker's net change over the 312 prompts is the sum of no change on supporting, 12 more on insufficient and seven fewer on negated passages, or five more correct answers. The reviewed change is ten fewer, one fewer and ten fewer, or 21 fewer. The checker moved the other way on insufficient passages in our earlier exploratory data (\cref{app:insufficient}), so its gain there is not a stable effect of the edit.

'''
C+=open('split_detail.tex').read()+'\n'+open('earlier.tex').read()+'\n'+open('gemma.tex').read()
# D selection
D=R(sec('app:search','\\section{Exploratory Analysis'),('\\section{Random-Search Comparator and Selection Details}','\\section{Selection Details and Random Search}'),vs) if '\\vskip 0.1in' in sec('app:search','\\section{Exploratory Analysis') else R(sec('app:search','\\section{Exploratory Analysis'),('\\section{Random-Search Comparator and Selection Details}','\\section{Selection Details and Random Search}'))
js=R(env('tab:judge-splits','table'),('[t]','[h]'),vs,('p{0.27\\columnwidth}','p{0.3\\textwidth}'),('\\setlength{\\tabcolsep}{3pt}','\\setlength{\\tabcolsep}{6pt}'))
norm=' The four families of random edits match the selected edit\'s norm to within $4.77 \\times 10^{-7}$.'
assert norm.strip()[:20] and '4.77 \\times 10^{-7}' in m
D=D.replace('is 0.317.\n','is 0.317.'+norm+'\n\n'+js+'\n',1); assert 'tab:judge-splits' in D
E_=R(sec('app:insufficient','\\section{Results by Evidence'),vs); F=R(sec('app:conditions','\\section{Stopping Prob'),vs)
# G stopping and rescue
eos=R(sec('app:eos','\\section{Length-Matched'),('\\section{Stopping Probabilities at Scripted Prefixes}\n\\label{app:eos}','\\subsection{Stopping probabilities at scripted prefixes}\n\\label{app:eos}'),vs)
resc=R(env('tab:rescue','table'),('[t]','[h]'),vs,('\\setlength{\\tabcolsep}{3pt}','\\setlength{\\tabcolsep}{6pt}'))
mat=R(sec('app:match','\\section{Trajectory'),('\\section{Length-Matched Control Details}\n\\label{app:match}','\\subsection{Length-matched random cuts}\n\\label{app:match}'),vs,('\\small','\\footnotesize\n  \\setlength{\\tabcolsep}{4pt}'))
s7=R(sec('sec:cross-match','\\subsection{Which Stopping'),('\\subsection{Length Controls on the Second Checkpoint}\n\\label{sec:cross-match}\n\n',''),('The pattern matches the first checkpoint.','The pattern matches the first model.'))
tr=R(sec('app:trajectory','\\section{Registered Work'),('\\section{Trajectory Replay and Exploratory Pairing}\n\\label{app:trajectory}\n','\\subsection{Which stopping probe ranks recovery?}\n\\label{app:trajectory}\n\n'+R(sec('sec:trajectory','\\section{Discussion'),('\\subsection{Which Stopping Probe Ranks Recovery?}\n\\label{sec:trajectory}\n\n',''),(' (\\cref{app:trajectory})',' (\\cref{tab:trajectory})'))),vs)
GG=r'''\section{Stopping and Rescue in Detail}
\label{app:stopping}

'''+R(open('rescue_detail.tex').read(),("models' scores for next token $v$, and","models' scores for next token $v$ (after the decoder's repetition penalty of 1.1), and"))+r'''\subsection{Rescue on both models}
\label{app:rescue}

'''+resc+r'''

Rescue stopped 174 answers earlier on Qwen2.5-0.5B, and it remained 7.18 points $[4.63, 9.95]$ below the unedited model. On Qwen3.5-0.8B the edit itself lowered accuracy by 5.32 points $[2.55, 8.33]$, and rescue finished 1.85 points below the unedited model $[-4.17, +0.46]$; equivalence was not tested. These comparisons are descriptive.

'''+eos+mat+s7+tr
# H reasoning
H=sec('sec:reasoning','\\section{Case Study II'); H=R(H,('\\section{Case Study I: Reasoning Repetition}\n\\label{sec:reasoning}','\\section{A Second Case: Reasoning Repetition}\n\\label{app:reasoning}\n\nWe applied parts of the same audit to a different task. We do not assume that the two cases share a mechanism.'),('\\subsection{Initial Improvement Does Not Reproduce}','\\subsection{The initial improvement does not reproduce}'),('\\subsection{Direction-Specific Repetition Under a Matched Intervention}','\\subsection{Repetition is specific to the direction}'))
pro=sec('app:prospective','\\section{Protocols Without'); pro=R(pro,(' Both are described in \\cref{app:echo,app:squad}.',''))
D=re.sub(r'% The aggregate report names.*\n% https://github\.com.*\n','',D)
# ROUND1: the second case stays in main.tex only
i=A.index('  \\item Reasoning test (\\cref{app:reasoning})'); j=A.index('\n',i); A=A[:i]+A[j+1:]
A=A.rstrip()+'\n\nWe also registered a test of a different edit, on repetition in a reasoning task. It concerns another question and is not reported here.\n\n\\paragraph{Task prompt.} Every prompt has a system message that reads ``Answer the question using ONLY the given context. If the context does not contain enough information, say so explicitly rather than guessing.\'\' The user message gives the passage after ``Context:\'\' and the question after ``Question:\'\'.\n\n'
_h=D.index('\\begin{figure}[h]'); D=D[:_h]+open('heldout_fig.tex').read()+'\n\n'+D[_h:]+('\n\n'+open('flip_fig.tex').read()+'\n\n' if os.path.exists('flip_fig.tex') else '')
t=f+A+B+C+D+E_+F+GG+pro.rstrip()+'\n\n\\end{document}\n'
open(P+'/workshop.tex','w').write(t)
lab=set(re.findall(r'\\label\{([^}]*)\}',t)); ref={x.strip() for r in re.findall(r'\\[cC]ref\{([^}]*)\}',t) for x in r.split(',')}
print('undefined refs:',sorted(ref-lab)); print('repeated labels:',[x for x in lab if t.count('\\label{'+x+'}')>1])
