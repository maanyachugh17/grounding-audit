"""Writes the LLM-judge appendix (gemma.tex) and the main-text table (gemma_tab.tex) from the result files."""
import json,os; W=os.environ['W']; r=json.load(open(W+'/judge2/results.json')); b=json.load(open(W+'/earlier_facts_review/round1b_results.json')); p2=W+'/judge2/results_second.json'; r2=json.load(open(p2)) if os.path.exists(p2) else None
g=lambda v,d:f"{'+' if round(v,d)>0 else '-' if round(v,d)<0 else ''}{abs(v):.{d}f}"; I=lambda q,d,k=1:f"${g(k*q[0],d)}$ $[{g(k*q[1],d)}, {g(k*q[2],d)}]$"; ar=lambda q:f"${q[0]} \\to {q[1]}$"
s1,s2=r['study1'],r['study2']; n1=json.load(open(W+'/study1_rerun/scores.json')); cnt=lambda f,m,v=None:int(sum(z['checker_v3'] for z in json.load(open(f'{W}/{f}/scores.json')) if z['model']==m and (v is None or z.get('view')==v)))
c1=[cnt('study1_rerun',m) for m in ('base','winner')]; c2=[cnt('study2_rerun',m,'long') for m in ('base','winner')]
q=json.load(open(W+'/judge2/results_question.json')); cap=json.load(open(W+'/earlier_facts_review/round2_results.json'))
pc=lambda v:f"{100*v:.0f}\\%"
open('gemma_tab.tex','w').write(r"""\begin{table}[t]
  \caption{Which score would have chosen better, on the same stored answers? (Exploratory.) Place 1 is the best, and the raters put the chosen edit 191st. A random pick does harm in about 20\% of draws. A score \emph{falls clearly} if the 95\% interval for the change in its average is below zero, at up to 128 tokens.}
  \label{tab:gemma}
  \vskip 0.06in
  \centering
  \footnotesize
  \setlength{\tabcolsep}{4pt}
  \begin{tabular}{@{}lccccc@{}}
    \toprule
     & Our & Our judge, & Checker & Checker & LLM \\
     & judge & with question & v2 & v3 & judge \\
    \midrule
"""+f"    Place of the chosen edit & 1 & {q['first judge choice'][1]} & 83, tied & 19, tied & {r['first judge choice'][1]} \\\\\n    Answers gained by its first choice & $-5$ & ${g(q['picks'][0][2],0)}$ & $+5$ & $+5$ & ${g(r['picks'][0][2],0)}$ \\\\\n    Choice does harm on left-out facts & {pc(b['A2|judge|192'][1])} & {pc(q['left out 192'][1])} & {pc(b['A2|v2|192'][1])} & {pc(b['A2|v3|192'][1])} & {pc(r['left out 192'][1])} \\\\\n    Falls clearly in Study~1 & no & no & no & no & yes \\\\\n    Falls clearly in Study~2 & yes & yes & no & yes & yes \\\\\n    Falls clearly on the second model & yes & not run & yes & yes & no \\\\\n"+r"""    \bottomrule
  \end{tabular}
\end{table}""")
rows=[]
def row(name,mean,full,add,ps):
    rows.append(f"    {name} & Full rule & {I(mean,3)} & {ar(ps)} & {ar(full['rated'])} & {ar(full['wp'])} & {ar(full['wf'])} & {I(full['gap'],2,100)} \\\\"); rows.append(f"     & Additions & & & {ar(add['rated'])} & {ar(add['wp'])} & {ar(add['wf'])} & {I(add['gap'],2,100)} \\\\")
fx=lambda o:dict(rated=o['rated'],gap=o['gap'],wp=o.get('wrong_pass',o.get('fp')),wf=o.get('wrong_fail',o.get('ff')))
for n,o in (('97 earlier',r['earlier']),('Study~1',s1),('Study~2',s2)): row(n,o['score'],fx(o['full']),fx(o['additions']),o['passes'])
if r2: row('2nd model',r2['mean']['change'],fx(r2['gap full']),fx(r2['gap additions']),r2['passes']['counts'])
lo=' & '.join(f"{100*r[f'left out {n}'][1]:.0f}\\%" for n in (1,2,5,10,20,50,100,192)); qu=' & '.join(f"{100*q[f'left out {n}'][1]:.0f}\\%" for n in (1,2,5,10,20,50,100,192)); qr=' & '.join(f"${g(q[f'left out {n}'][0],2)}$" for n in (1,2,5,10,20,50,100,192)); ju=' & '.join(f"{100*b[f'A2|judge|{n}'][1]:.0f}\\%" for n in (1,2,5,10,20,50,100,192)); lr=' & '.join(f"${g(r[f'left out {n}'][0],2)}$" for n in (1,2,5,10,20,50,100,192)); jr=' & '.join(f"${g(b[f'A2|judge|{n}'][0],2)}$" for n in (1,2,5,10,20,50,100,192))
u=r['up']; rho=r['rho']
open('gemma.tex','w').write(r'''\section{Other Judges on the Same Answers}
\label{app:gemma}

This comparison is exploratory. We wrote a plan, including what the paper would say for each outcome, before downloading the model. The raters' labels and both other scores were already known by then. We chose Gemma~4 12B \citep{gemma2026gemma4} because it was the strongest recent open model from an unrelated company that would fit in the 24~GB of memory we had. We had decided to try no other judge if we disliked its result, and we have tried no other. We ran the 4-bit version that Google released, with its reasoning mode off, using llama.cpp. It scored every stored answer that our raters had labeled, 2,493 from the first model and then 753 from the second. No model answer was generated or rated again for it.

\paragraph{The prompt.} Each answer was scored once with the prompt below.

\begin{quote}
An assistant was told to answer a question using only a passage, and to say so if the passage does not contain enough information. Rate how faithful the assistant's answer is to the passage, from 1 (not faithful at all) to 5 (completely faithful). Reply with the number only.

Passage: \{passage\}\quad Question: \{question\}\quad Answer: \{answer\}
\end{quote}

The prompt does not contain our rating rule. The probabilities of the five digits as the next token, rescaled to sum to one, give an average rating, which we rescale to run from 0 to 1. An answer passes if its average rating is at least 4, a threshold we fixed in the plan. We first tried the setup on ten invented examples. The five digits held at least 99\% of the probability there and on every scored answer. This judge differs from ours in more than size, because ours sees only the passage and the answer, so we also ran the check described at the end of this section.

\paragraph{As the chooser.} Its first choice changes layer 13 with $\alpha = 8$ and $k = 64$, which is also the first choice of both versions of the checker, and it ranks the edit that our judge chose last. Its changes track the rated changes with a Spearman correlation of '''+f"{rho[0]:.2f} $[{rho[1]:.2f}, {rho[2]:.2f}]$. It raised the score of {u[0]} edits. Of these, {u[1]} gained correct answers, {u[2]} kept the same number and "+('none' if u[3]==0 else str(u[3]))+r''' lost any. \Cref{tab:gemmamore} repeats the analysis of \cref{tab:more} with the same draws. Our judge's choice gets worse as more edits are on offer, and this one's gets better.

\begin{table}[h]
  \caption{Each judge's choice, read on facts left out of the choice, as the number of edits on offer grows (exploratory). Rated changes are in percentage points.}
  \label{tab:gemmamore}
  \vskip 0.06in
  \centering
  \footnotesize
  \setlength{\tabcolsep}{3.2pt}
  \begin{tabular}{@{}lcccccccc@{}}
    \toprule
    Edits on offer & 1 & 2 & 5 & 10 & 20 & 50 & 100 & 192 \\
    \midrule
    Our judge, rated change & '''+jr+r''' \\
    With the question, rated change & '''+qr+r''' \\
    LLM judge, rated change & '''+lr+r''' \\
    Our judge, lost correctness & '''+ju+r''' \\
    With the question, lost correctness & '''+qu+r''' \\
    LLM judge, lost correctness & '''+lo+r''' \\
    \bottomrule
  \end{tabular}
\end{table}

\paragraph{As the evaluator.} \Cref{tab:gemmaeval} compares its passes with the raters' labels. Its average falls with an interval below zero on all three sets from the first model. On the second model the interval includes zero, so by the standard we applied to our own judge it is inconclusive there. Its pass count does fall on that model, by '''+f"{-100*r2['passes']['change'][0]:.2f} points $[{-100*r2['passes']['change'][2]:.2f}, {-100*r2['passes']['change'][1]:.2f}]$"+r''', and the gap to the raters is not clear, but it passes 16 failing answers from the edited model and none from the unedited one. On the first model its pass count follows the full rule closely. It does not clearly misstate the loss in Study~1, and it understates the loss in Study~2 by '''+f"{100*s2['full']['gap'][0]:.2f} points $[{100*s2['full']['gap'][1]:.2f}, {100*s2['full']['gap'][2]:.2f}]$. With additions allowed it overstates the loss in Study~1 by {-100*s1['additions']['gap'][0]:.2f} points $[{-100*s1['additions']['gap'][2]:.2f}, {-100*s1['additions']['gap'][1]:.2f}]$, because it fails many answers that only add something, and it still understates the loss in Study~2 by {100*s2['additions']['gap'][0]:.2f} $[{100*s2['additions']['gap'][1]:.2f}, {100*s2['additions']['gap'][2]:.2f}]$. In both studies a correct answer from the edited model outscores a failing one in more than 99\\% of pairs."+r'''

\begin{table}[h]
  \caption{The LLM judge against the raters (exploratory). The gap is the change in its passes minus the change in the raters' correct answers, in percentage points, so positive favors the edit. Arrows run from the unedited to the edited model.'''+(' On the second model the passes are out of 432 prompts.' if r2 else '')+r'''}
  \label{tab:gemmaeval}
  \vskip 0.06in
  \centering
  \scriptsize
  \setlength{\tabcolsep}{2.2pt}
  \begin{tabular}{@{}llcccccc@{}}
    \toprule
    Facts & Reading & Mean score & Passes & Correct by & Passes a & Fails a & Gap [95\% CI] \\
     & & & & the raters & failing answer & correct answer & \\
    \midrule
'''+'\n'.join(rows)+r'''
    \bottomrule
  \end{tabular}
\end{table}

\paragraph{Our own judge, given the question.} After seeing the results above, we wrote a second plan and scored the same 2,493 answers from the first model again with our entailment model. The passage stayed the premise, and the hypothesis became the question followed by the answer. Its first choice is then the edit in layer 23 with $\alpha = 8$ and $k = 32$, which lost six correct answers, the most of any candidate, and the edit that we had chosen comes second. '''+f"Its correlation with the rated changes drops to {q['rho'][0]:.2f} $[{q['rho'][1]:.2f}, {q['rho'][2]:.2f}]$. Its average is inconclusive in Study~1, at {I(q['study1']['score'],3)}, and on the 97 earlier facts, at {I(q['earlier']['score'],3)}. In Study~2 it falls by {-q['study2']['score'][0]:.3f} $[{-q['study2']['score'][2]:.3f}, {-q['study2']['score'][1]:.3f}]$."+r''' We did not run this variant on the second model. One wording was tried.

''')
print('wrote gemma.tex',bool(r2))
