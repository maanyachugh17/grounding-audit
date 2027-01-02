import json,os,sys,statistics as st
W,S,P=os.environ['W'],os.environ['S'],os.environ['P']; sys.path[:0]=[W+'/earlier_facts_review',S+'/reanalysis']
import numpy as np, choose
n=choose.names; Rt=choose.D['rated'].sum(1)
def cells(k):
    v=choose.D[k].sum(1); up=v>1e-9; top=sorted(range(192),key=lambda i:(-round(float(v[i]),9),n[i]))[:10]
    return [int(up.sum()),int((Rt[up]>1e-9).sum()),int((abs(Rt[up])<1e-9).sum()),int((Rt[up]<-1e-9).sum())],100*st.mean(Rt[i] for i in top)/96
c={k:cells(k) for k in ('judge','v2','v3')}; print(c); assert c['judge'][0]==[117,50,52,15] and c['v2'][0]==[82,47,21,14] and abs(c['v2'][1]-1.67)<.01 and abs(c['judge'][1]-1.25)<.01
e=open('earlier.v16.tex').read()
def R(a,b,k=1):
    global e; assert e.count(a)==k,(e.count(a),a[:80]); e=e.replace(a,b)
u=c['v3']; R("& not planned & not planned \\\\",f"& {u[0][0]}: {u[0][1]} / {u[0][2]} / {u[0][3]} & ${u[1]:+.2f}$ \\\\")
d=json.load(open(W+'/earlier_facts_review/round3d_results.json')); a=json.load(open(W+'/earlier_facts_review/round3_results.json')); b=json.load(open(W+'/earlier_facts_review/round3b_results.json')); q=json.load(open(W+'/earlier_facts_review/round3c_results.json'))
g=lambda v,k=2:f"{v:+.{k}f}" if round(v,k) else f"{0:.{k}f}"
I=lambda x,u=100,k=2:f"${g(u*x[0],k)}$ $[{g(u*x[1],k)}, {g(u*x[2],k)}]$"
rows=''
for s,l in (('study1_rerun','Study~1'),('study2_rerun','Study~2'),('study6_rerun','2nd model')):
    for t,m in (('supporting','Supporting'),('insufficient','Insufficient'),('contradicting','Negated')):
        rows+=f"    {l if t=='supporting' else ''} & {m} & {I(d[f'{s}|{t}|rated'])} & {I(d[f'{s}|{t}|checker'])} & {I(d[f'{s}|{t}|judge'],1,3)} \\\\\n"
    if s!='study6_rerun': rows+='    \\addlinespace[2pt]\n'
h=lambda k:(lambda z:f"{z[0]:.2f} $[{g(z[1])}, {g(z[2])}]$")(q['half score, other half rated, '+k])
new=r'''
\paragraph{Does the rule make the chosen edit look bad?} A reviewer of an earlier draft raised this and the next two questions. We wrote a plan before computing each answer, except for the two checks marked below. They use stored answers and labels only. With unsupported additions allowed, the unedited model still has 38 correct answers and the chosen edit has 34, a change of '''+I(a['chosen change, points'],1)+rf''' points. Two other candidates also end at 34 and none is lower. On facts left out, the judge's choice loses correctness in {100*a['judge']['harm']:.0f}\% of the redraws under this rule, checker v2's in {100*a['v2']['harm']:.0f}\%, checker v3's in {100*a['v3']['harm']:.0f}\% and a random pick in {100*a['random harm']:.0f}\%. Half of the candidates have a negative $\alpha$. Among the 96 with a positive one, the judge's correlation with the ratings is {a['judge']['rho_pos_full']:.2f} under the full rule.

\paragraph{{Where the judge's gain came from.}} The chosen edit raised the judge's mean score by {b['gain supporting'][1]:.3f} on the 32 supporting prompts and by {b['gain insufficient'][1]:.3f} on the 32 insufficient ones, and lowered it by {-b['gain contradicting'][1]:.3f} on the negated ones. The rated count fell on all three, by two, two and one. Both answers fail on 56 of the 96 prompts. These prompts add {b['gain base 0 edited 0'][1]:.3f} to the mean over all 96, more than the whole gain of 0.063, and the judge's score rises on 34 of them. Their answers went from {d['both fail'][1]:.1f} to {d['both fail'][2]:.1f} words on average, and those on the other 40 prompts from {d['others'][1]:.1f} to {d['others'][2]:.1f}. This shows where the gain came from. It does not show that length caused it.

\paragraph{{Does the ranking carry over to other facts?}} In 1,000 random splits we ranked the edits by a score on 16 facts and correlated this with the rated change on the other 16, in both directions. The median Spearman correlation is {h('judge')} for the judge, where brackets give the middle 95\% of the halves. We had fixed in advance that the abstract would call the judge's ranking sensible only if that range lay above zero, and it does not. After seeing this we added two checks. The other scores do little better, with {h('v2')} for checker v2, {h('v3')} for v3 and {h('llm')} for the LLM judge. The ratings themselves reach {h('rated')}. Only {q['facts that ever change']} of the 32 facts ever change a rating under any edit, and five of them hold {100*q['share of all changes on the top 5 facts']:.0f}\% of the changes. Choosing by the ratings themselves still does harm on left-out facts in {100*q['choice by rated'][1]:.0f}\% of the redraws. The chosen edit loses correct answers on {q['facts where the chosen edit loses, gains'][0]} facts and gains on {q['facts where the chosen edit loses, gains'][1]}, and its rated change is negative in {100*q['chosen edit, harm in other half']:.0f}\% of the halves.
'''
k="\n\\section{Regenerated Answers for Studies 1, 2 and 6}"; R(k,new+k)
r1,r2=b['relation study1'],b['relation study2']; L=lambda z,x:z[x][1]-z[x][2]
tab=r'''
\begin{table}[h]
  \caption{Change with the edit by passage type in the regenerated answers of up to 128 tokens (exploratory). Ratings follow the full rule and come from the AI raters. Ratings and checker v3 are in percentage points, and the judge is on its 0-to-1 scale. \Cref{tab:earlier} has the 97 earlier facts.}
  \label{tab:types}
  \vskip 0.06in
  \centering
  \footnotesize
  \setlength{\tabcolsep}{4pt}
  \begin{tabular}{@{}llccc@{}}
    \toprule
    Facts & Passage & Ratings [95\% CI] & Checker v3 [95\% CI] & Judge [95\% CI] \\
    \midrule
'''+rows+r'''    \bottomrule
  \end{tabular}
\end{table}

\paragraph{The loss by topic.} In our raters' labels, '''+f"{L(r2,'author')+L(r2,'director')} of the 41 net lost answers in Study~2 come from book authors ({L(r2,'author')}) and film directors ({L(r2,'director')}), and only {L(r2,'atomic number')} from atomic numbers and {L(r2,'capital')} from state capitals. In Study~1 the 26 net lost answers are spread over more topics, with {L(r1,'author')} from authors, {L(r1,'capital')} from capitals, {L(r1,'developer')} from developers and no more than three from any other.\n"
k="\n\\paragraph{Giving the judge more edits to choose from.}"; R(k,tab+k); open('earlier.tex','w').write(e)
p=P+'/references.bib'; x=open(p).read()
if 'min2023factscore' not in x: open(p,'a').write('''
@inproceedings{min2023factscore,
  title     = {{FActScore}: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation},
  author    = {Min, Sewon and Krishna, Kalpesh and Lyu, Xinxi and Lewis, Mike and Yih, Wen-tau and Koh, Pang Wei and Iyyer, Mohit and Zettlemoyer, Luke and Hajishirzi, Hannaneh},
  booktitle = {Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing},
  year      = {2023},
  note      = {arXiv:2305.14251}
}

@inproceedings{dubois2024length,
  title     = {Length-Controlled {AlpacaEval}: A Simple Way to Debias Automatic Evaluators},
  author    = {Dubois, Yann and Galambosi, Bal{\\'a}zs and Liang, Percy and Hashimoto, Tatsunori B.},
  booktitle = {Conference on Language Modeling},
  year      = {2024},
  note      = {arXiv:2404.04475}
}
''')
