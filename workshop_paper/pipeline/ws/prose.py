"""Builds front.tex: new running text, with the figures, Table 1 and the agreement table kept from front.before_prose.tex. slots.json fills the second-model parts."""
import json,os,re
o=open('front.before_prose.tex').read()
def env(l):
    i=o.index('\\label{'+l+'}'); k='figure' if l.startswith('fig') else 'table'; s=o.rindex('\\begin{'+k+'}',0,i); return o[s:o.index('\\end{'+k+'}',i)+len('\\end{'+k+'}')]
def sub(t,*pr):
    for a,b in pr: assert t.count(a)==1,(t.count(a),a[:70]); t=t.replace(a,b)
    return t
pend=re.findall(r'\\pending\{[^}]*\}',o[o.index('\\begin{abstract}'):o.index('\\section*{LLM Usage}')]); assert len(pend)==2
eq=o[o.index('\\begin{equation}'):o.index('\\end{equation}')+14]
SL=json.load(open('slots.json')) if os.path.exists('slots.json') else {}
head=o[:o.index('\\begin{abstract}')]; tail=o[o.index('\\section*{LLM Usage}'):]
fh=sub(env('fig:hidden'),("Study~2's judge and checker rows are exploratory and use regenerated answers.","Study~2's judge and checker rows are exploratory and come from regenerated answers."))
fw=sub(env('fig:where'),(" \\Cref{tab:split} gives intervals."," Intervals are in \\cref{tab:split}."))
import re as _re; _n=len(fw); fw=_re.sub(r' Each automated value is the mean of two halves, which can differ: the checker.s \$\+11\.5\$ averages \$\+17\.3\$ and \$\+5\.8\$\.','',fw); assert len(fw)<_n
main=r'''\begin{table}[t]
  \caption{Change in each score with the edit. Parentheses give the token limit, or mark answers cut to matched word counts. Reviewers and checker are in percentage points of correct answers, and the judge is on its 0-to-1 scale. The counts of correct answers are out of 312 prompts in Study~1 and 432 elsewhere. Brackets are 95\% intervals. Stars mark the two registered primary endpoints ($p = 0.0009$ and $p = 0.00002$). The other reviewed changes are descriptive, and @@CAP@@.}
  \label{tab:main}
  \vskip 0.06in
  \centering
  \footnotesize
  \setlength{\tabcolsep}{2.2pt}
  \begin{tabular}{@{}lcccc@{}}
    \toprule
    Test & Correct & Reviewers & Checker & Judge \\
    \midrule
    Study~1 (128) & $126 \to 105$ & $-6.73^{*}$ $[-10.26, -3.21]$ & $+1.60$ $[-1.92, +5.13]$ & $-0.016$ $[-0.058, +0.025]$ \\
    Study~2 (24) & $188 \to 161$ & $-6.25^{*}$ $[-8.80, -3.94]$ & $-3.94$ $[-5.79, -2.08]$ & $-0.095$ $[-0.127, -0.063]$ \\
    Study~2 (128) & $191 \to 149$ & $-9.72$ $[-12.50, -6.94]$ & $-2.78$ $[-5.32, -0.23]$ & $-0.081$ $[-0.121, -0.041]$ \\
    Study~2 (matched) & $174 \to 145$ & $-6.71$ $[-10.19, -3.47]$ & & \\@@ROW@@
    \bottomrule
  \end{tabular}
\end{table}'''
body=r'''\begin{abstract}
Editing a language model's weights is a cheap way to change how it behaves, but someone still has to decide whether the edit worked. Reading the answers is slow, so the decision is often left to an automated score. We follow one such decision to its consequences. A small entailment model, used as a judge, picked one edit as the best of 192 for keeping a small model's answers faithful to a source passage. Its gain disappeared on held-out facts. We then froze the edit and ran two preregistered tests on new facts, and in both it made the model less faithful. AI-reviewed correctness fell by more than six points, under a strict rule that also fails unsupported additions. A string-matching checker missed the first loss and, on full-length answers, understated the second. When AI raters read the answers of all 192 candidates, only one did worse than the judge's favorite. The judge's gain had come from answers that were wrong both before and after the edit, and that had grown much longer. On those same answers its scores agreed well with the ratings, which would have looked reassuring, but the agreement vanished on facts left out. A current LLM judge ranked the same edit last. This is one search on small models, labeled by AI systems and not by independent human raters, so it shows that such a failure can happen and not how often. An edit chosen by a score needs its own test on new data.
\end{abstract}

\section{Introduction}
\label{sec:introduction}

Ask a small language model who wrote \emph{The Stranger}, hand it a passage that never names the author, and it may tell you that the book ``was written by American author Henry James.'' The passage does not say this, and it is not true. We tried to cure this habit by finding a direction in the model's activations that separates unsupported answers from supported ones, and then editing the weights to suppress it. The edit is cheap and needs no training run. Checking that it worked is the expensive part, because it means reading a great many answers. So we asked an automated judge to score 192 versions of the edit, and we kept the one it liked best.

On held-out facts the judge's gain disappeared. We then froze the winning edit and registered a test of whether it makes the model worse on facts that had played no part in choosing it. Two AI systems read every distinct answer against a written rule, and a human, with AI assistance, settled the few cases where they disagreed. By their reading, the edit that was meant to make the model more faithful to its source had made it less so. They marked 126 of 312 answers correct before the edit and 105 after it. The automated averages gave little sign of this (\cref{fig:hidden}). The judge that had chosen the edit barely moved, and a simple string-matching checker counted five more correct answers than before.

@@FIG1@@

The question about \emph{The Stranger}, which we picked by hand from that test, shows one way this can happen. After the edit the model still says that Henry James wrote the book, but it goes on to add that the passage ``does not provide any additional details about the author's name.'' The checker looks for a phrase of that kind, finds one, and marks the answer correct. The judge scores the first answer 0.000 and the second 0.459, although both are equally false.

We repeated the test on a second set of new facts, and reviewed correctness fell again. Both scores fell this time, but the checker reported much less harm than a close reading of the full answers did. We then went back to the original choice and had the answers of all 192 candidates read. On those prompts its favorite was the second-worst edit in the set, and a current LLM judge, given the same answers, put it last. The judge had rewarded longer answers that were still wrong.

This matters beyond one edit because changing a model from the inside is a serious proposal for making models safer. Directions in activations have been used to make models more truthful \citep{li2023inference} and to work on honesty and harmlessness \citep{zou2023representation}. Edits to weights have been used to reduce toxic output \citep{wang2024detoxifying}, and the same kind of edit can switch refusal off \citep{arditi2024refusal}. All of this work depends on being able to tell whether a change helped. What we care about is often too expensive to check as often as we would like \citep{amodei2016concrete}, so a cheaper score stands in for it, and that is only safe if the score would notice a change that does harm. A judge that agrees with people in general can still get a \emph{change} wrong \citep{schultzberg2026surrogacy,fiedler2026bias,li2026frozen}. The stakes in our case are far lower, with small models, a strong edit and synthetic passages.


It is already known that a score can stop being a good guide once it is used to choose \citep{gao2022scaling}, and that a weak evaluator can pick worse answers than no selection at all \citep{kim2025scaling}. Our contribution is a measured case for model edits, followed from the choice to its consequences. We show that the edit an automated judge liked best was among the worst of its candidates, where its gain came from, and why its agreement with the ratings was no safeguard (\cref{sec:selection}). We report two registered losses from that edit and what the cheap scores made of them, and a second model on which the same recipe did harm (\cref{sec:loss}). We trace how each score went wrong (\cref{sec:where}), and we test which judges would have chosen better (\cref{sec:lessons}).

\section{The Edit, the Task and the Scores}
\label{sec:setup}

The edit is a rank-one change to a single layer. For a layer $\ell$, let $u_\ell = \operatorname{normalize}(\mu_{\ell,A} - \mu_{\ell,B})$ be the difference between mean hidden states on hallucinated ($A$) and grounded ($B$) responses. Let $W_\ell$ be the MLP down-projection, let $s_\ell = W_\ell^{\top} u_\ell$, and let $m_\ell$ be a binary mask that keeps the $k$ columns with the largest signed values of $s_\ell$. The edited weights are
@@EQ@@
Each selected column's component along $u_\ell$ is multiplied by $1-\alpha$, so $\alpha = 1$ would remove it. The edit we study has $\alpha = 8$, which reverses the component at seven times its size, so our results concern a strong edit. We fitted $u_\ell$ on 84 separate prompts. The labels for that step came from the checker, so correctness labels did enter the pipeline, although the judge alone made the final choice.

Our facts are short and checkable, such as capitals, authors, film directors and atomic numbers (\cref{app:studies}). Fixed templates turn each fact into three prompts, one for each of three synthetic passages. A \emph{supporting} passage states the answer, an \emph{insufficient} passage leaves it out, and a \emph{negated} passage rules out one plausible wrong answer without giving the right one. A faithful model should answer from the first, say that it cannot tell from the second, and either reject the wrong value or abstain on the third. Answers are decoded greedily, with the model's default repetition penalty of 1.1, and stop after at most 128 new tokens.

@@TAB1@@

We scored the answers in three ways (\cref{tab:scores}). The AI reviewers, Codex and Claude, read blinded prompt--answer pairs and fail any answer that adds something the passage does not support, even if the addition is true. A human settled their disagreements with AI assistance, so we do not treat these labels as independent human validation (\cref{app:review} prints the rule). Later we also use labels from a separate group of Claude models, the \emph{AI raters}, with no human involved.

We call a result \emph{preregistered} when it is the primary endpoint of a protocol committed before that study's outputs or measurements existed. Results that we chose to look at after seeing data are \emph{exploratory}, and secondary or unadjusted summaries are \emph{descriptive}. The registrations are local commits without independent timestamps. Intervals are 95\% percentile bootstraps over whole facts, and $p$-values come from two-sided sign-flip tests over facts, so both describe the sampling of facts within a set and not the choice of edit or of topics. \Cref{app:studies} lists all eight studies, and \cref{app:prospective} the registered work without results.

\section{Choosing the Edit}
\label{sec:selection}

We worked with Qwen2.5-0.5B-Instruct \citep{qwen2024qwen25} and searched its 24 layers with $\alpha \in \{-8, -4, 4, 8\}$ and $k \in \{32, 64\}$, which gives 192 candidate edits. A negative $\alpha$ strengthens the component instead.@@PEND1@@ Each candidate answered the same 96 selection prompts, and we kept the one with the highest mean judge score. That edit changes the last layer with $\alpha = 8$ and $k = 64$, at the edge of the grid. It raised the judge's score from 0.346 to 0.409 and left the score of the checker we had then where it was.

On 97 held-out facts the gain was gone, and the judge's score was slightly lower than without the edit, with an interval that includes zero (\cref{app:search}). The checker fell clearly on the same facts, by 6.19 points in the version we use from here on. That alone was a reason to stop. We instead froze the edit and registered a direct question, whether it reduces correctness on new facts.

Once the registered studies were finished, we went back and had two AI raters read all 517 distinct answers to the selection prompts under the rule from Study~1. They agreed on 515 of them (\cref{app:earlier}). The unedited model got 38 of the 96 prompts right and the chosen edit got 33, a loss of 5.2 points $[-10.4, 0.0]$. Only one of the 192 candidates did worse. It was the same edit with half as many columns, and the judge had ranked it third (\cref{fig:selection}A). The strict rule is not what makes the edit look bad. With additions allowed it still goes from 38 to 34, and no candidate does worse. Everything in this section is exploratory.

The judge's gain came from answers that were wrong. On 56 of the 96 prompts the model failed both before and after the edit. Its answers there grew from 8 words to 38 on average, and their judge scores rose. Those prompts account for more than the whole gain, since on the other 40 the judge's total fell slightly. Length is also what sets the two bad edits apart. Their answers averaged about 28 words over all prompts, while the unedited model averaged 8.8 and no other candidate went above 10.7.

@@FIG2@@

A check of the judge on these same answers would have looked reassuring. Across the 192 edits its changes track the rated changes with a Spearman correlation of 0.64 $[0.30, 0.87]$. That agreement does not carry over to other facts. When the judge scores the edits on half of the facts and the ratings come from the other half, the median correlation over random halves is 0.02. The ratings themselves reach only 0.14 in the same test, because five facts account for 79\% of all the changes, so 32 facts were too few to rank most of these edits by any score we tried. The harm from the chosen edit is steadier, and it appears in 95\% of the halves.

We also redrew the 32 facts 10,000 times, offered each score a random subset of the edits, and read its choice on the facts left out. The judge's choice got worse as the number of edits grew (\cref{fig:selection}B). With all 192 on offer it lost correctness in 58\% of the draws, against about 20\% for an edit picked at random. The two long-answer edits cause this, and without them the figure is 12\%, although we thought of that rule after seeing the result. The checker would have picked a better edit on these prompts, but in the version we had at the time its choice still lost correctness in 44\% of the draws (\cref{tab:gemma}). Judges that pick the best of several answers to one prompt show a similar gap between agreeing overall and choosing well \citep{landesberg2026best}.

\section{Testing It on New Facts}
\label{sec:loss}

We ran the frozen edit once on 104 facts that had played no part in choosing it, or 312 prompts. We had defined harm in advance as an interval for the change in reviewed correctness that lies entirely below zero, and the result met that definition. Correct answers fell from 126 to 105, a loss of 6.73 points (\cref{tab:main}), with 29 prompts going from correct to incorrect and eight the other way.

The two automated averages do not show this loss. The checker's interval includes zero and does not overlap the reviewers' interval, so noise alone is an unlikely explanation, and we say that the checker \emph{missed} the loss. The judge works on a different scale. Its average barely moved, but its interval is wide enough to include a fall of 15\% of its starting score, and we call it \emph{inconclusive}. Neither term was part of the registration. Only answer length moved sharply, from about 9 words to about 36.

@@MAIN@@

Longer answers have more room to break a strict rule, so our second preregistered test scored only the first 24 tokens. It used 144 further facts, or 432 prompts, and reviewed correctness fell again, by 6.25 points. At the full 128 tokens the loss was larger, and it was still there when we cut both models' answers to the same number of words, so it does not come only from scoring more words. It is also uneven across topics. In a second reading by our raters, 38 of the 41 net lost answers at 128 tokens came from the authors and directors, which are two of the study's four topics, and 11 of the 42 newly failed answers were incoherent.

Study~2 was run without automated scores, and its answers were missing from our records. We regenerated them from the original model, edit and prompts, and they match all 14 recorded summaries (\cref{app:rerun}). We already knew the reviewed results, which makes this part exploratory. This time both scores fell clearly. At 24 tokens the checker's loss was not far from the reviewers', but at 128 it was 2.78 points against their 9.72. The evidence that the scores behave differently on the two tests is weak (\cref{app:split}).@@TEST3@@

A random edit of this size usually does less harm. On the 97 earlier facts our raters read one random edit with the same norm from each of four families, and all four kept far more answers correct than the selected edit did, although one of them also lost 3.44 points (\cref{app:earlier}). The checker put it below all 120 random edits that we tried there, but inside their range on Study~1's facts (\cref{fig:flip}).

\section{How the Scores Went Wrong}
\label{sec:where}

@@FIG3@@

\Cref{fig:where} splits the scores from Study~1 by type of passage, and it shows that the two averages hide the loss in different ways. On supporting passages the reviewers counted ten fewer correct answers and the checker counted no net change, because it passes any answer that names the right value and avoids the one listed wrong value, whatever else the answer says. On insufficient passages the checker counted 12 more correct answers while the reviewers counted one fewer. There it passes any answer that contains a stock phrase about missing information and names neither listed value, which is how the answer about Henry James gets through. Negated passages account for the other half of the reviewed loss. The checker did fall there, but its gain elsewhere more than cancelled that fall.

The judge moved in opposite directions on different passages. On supporting passages its score fell by 0.145, on insufficient passages it rose by 0.103, and averaging the two hides most of the fall. The fall is not a dependable warning, because the judge fell by almost the same amount on supporting passages in Study~2, where the reviewers counted only two fewer correct answers out of 144. The rise on insufficient passages came back there at 128 tokens, for both the judge and the checker, while the reviewers counted three fewer correct answers. It is not a stable effect of the edit, though. The checker fell on those passages on the 97 earlier facts, and both scores fell on the second model, where the raters' count fell too (\cref{tab:types}).

The judge also ranks single answers well, which does not save its average. On the earlier facts, a correct answer from the edited model outscores a failing one 96\% of the time. But failing answers from the edited model score 0.113 on average, against 0.006 for failing answers from the original, and this offsets the growing number of failures.

Some of the loss comes from answers that run on, and stopping earlier is known to help \citep{spataru2024know,yue2024less,lee2026say}. Letting the unedited model decide when to stop recovered part of the loss on this model, but a registered joint replication on the second model failed, so we do not offer stopping as a general explanation (\cref{app:stopping}).

\subsection{What the checker lets through}
\label{sec:flip}

On the first model, the edited version collects many more passes from the checker than it deserves. AI raters read @@NSETS@@ sets of answers in full, and \cref{tab:agree} compares the checker with their reading. Before the edit the checker wrongly passed at most @@MAXB@@ answers in any set, and afterwards it wrongly passed @@RANGE@@ under the full rule. The four random edits that we rated on the earlier facts gave two to five undeserved passes each, against 24 for the chosen edit. Testing the checker on the original model alone would not have shown this.

@@AGREE@@

The first set is the stored answers to the 97 earlier facts, and the others are regenerated (\cref{app:rerun}). Two raters saw only the question, the passage and the answer, and a third, the same model as the first, settled the few disagreements. We already knew the automated scores, so this section is exploratory. In Study~1 they count 131 correct answers before the edit and 105 after it, where the original review has 126 and 105.@@SET4@@

The checker was never built to notice unsupported additions, so we scored every set again with these allowed. By the raters' labels, which put the losses at 8.33 points in Study~1 and 9.49 in Study~2, this shrinks them to 4.49 and 8.80, and both intervals stay below zero. On the earlier facts it also explains most of the gap, but on the full-length answers of Studies~1 and~2 the checker still understates the loss by about six points.@@RULE@@ Even with additions allowed, the checker passed 17 bad answers from the edited model in Study~1 and 26 in Study~2. Most of these, 12 and 23, state something false.

\section{What Would Have Caught It}
\label{sec:lessons}

We asked whether another judge would have avoided this choice, using only answers that our raters had already labeled. We first tried a current LLM, Gemma~4 12B \citep{gemma2026gemma4}, which saw the passage, the question and a description of the task, and rated each answer's faithfulness from 1 to 5. Our own judge had never seen the question, so after seeing that result we also gave it the question together with the answer. Each had a plan fixed before running, and we tried no other judge (\cref{app:gemma}).

@@GEMMA@@

As \cref{tab:gemma} shows, the LLM judge ranks the edit we had chosen last, and none of the 86 edits whose score it raised lost any correct answers. Its first choice gained five correct answers. Both versions of the checker chose that same edit, which we never ran on new facts, so the LLM judge is not clearly a better chooser than the later checker, or than our judge with a length limit. Seeing the question did not help our judge. Its choice then lost correctness in 82\% of the draws, though we tried only one wording.

An entailment model is a poor fit for this task. Such models learn from single sentences and do better when documents are split into sentences \citep{laban2021summac}, which we did not try. A passage also rarely entails the statement that it does not say something, and 13 abstentions that the checker accepted on the earlier facts got anything from 0.003 to 0.998. Entailment scores are also known to rise when empty phrases are added to a text, while a prompted LLM hardly reacts \citep{ramprasad2024automatic}.

As evaluators the two judges are closer. On full-length answers, each judge's average falls clearly on two of the three sets, and they miss different ones. Ours was inconclusive in Study~1, and the LLM judge's average moves by only $-0.015$ $[-0.033, +0.004]$ on the second model. The number of answers that the LLM judge passes, at a mark fixed in advance, falls clearly on all three. On the second model it falls by 3.47 points $[1.16, 5.79]$ against the raters' 5.09, and it still passes 16 failing answers from the edited model and none from the original. We did not score the 24-token answers of Study~2, its registered endpoint, with the LLM judge.

Simpler checks would have been enough here. The held-out facts had already cast doubt on the edit, and answers had roughly tripled in length on the selection prompts. A score should be checked on answers from the edited model as well as the original \citep{schultzberg2026surrogacy,landesberg2025causal}, and on facts that were not used for choosing. When an average has not moved, it helps to report the largest loss that its interval still allows.

\section{Related Work}
\label{sec:related}

Our edit builds on work that finds and removes single directions in a model's activations \citep{arditi2024refusal}, and a similar edit has reduced reasoning loops \citep{syed2026bias}. Several studies have found that edits like these deliver less than they first seem to. Edits can harm general abilities \citep{gu2024model}, a successful one rarely repeats across runs \citep{liu2026awebench}, and reported success drops sharply under more realistic evaluation \citep{yang2025mirage}. One preregistered check recovered most of a released edit's gain by changing inference settings \citep{cochran2026inference}. Choosing by a judge is common, and one large steering benchmark picks each intervention's strength that way before testing it on held-out instructions \citep{wu2025axbench}. Repeated selection on a small set is known to inflate the winner's measured gain \citep{hu2026winner}. The closest audit to ours compares an agent's edit with random edits of the same shape \citep{koltcov2026scalpel}.

Others have found that the evaluation itself can be what fails. Weak scoring has made jailbreaks look more effective than they are \citep{souly2024strongreject}, and steering has often been judged by demonstration \citep{pres2024steering}. Short and long-form evaluations of edits agree only weakly \citep{rosati2024longform}, string matching tends to pass wrong answers from edited models \citep{pohl2025principled}, and steering against unfaithful answers can look safe on standard checks and still fail under shifted inputs \citep{goyal2026steering}. In fine-tuned models, proxy scores and an LLM judge have masked forgetting \citep{zhang2026resolution}. We follow one frozen edit from selection through registered tests. @@PEND2@@

Model-based judges favor longer answers, among other biases \citep{zheng2023judging}, which can be partly corrected \citep{dubois2024length}, and judges that are stable under harmless rewording can still miss changes in meaning \citep{chen2026judge}. Benchmarks now test whether models stay faithful to passages that lack an answer \citep{ming2025faitheval}, and long answers can be checked claim by claim \citep{min2023factscore} or by small models trained for it \citep{tang2024minicheck}. Entailment models are widely used for it too \citep{honovich2022true}, although they can rely on lexical overlap \citep{mccoy2019right}. In hallucination detection, length alone can rival complex detectors \citep{janiak2025illusion}.

\section{Limitations and Conclusion}
\label{sec:limitations}

Our evidence covers one strong edit recipe, two small models from one family, and synthetic passages whose facts were not all checked against outside sources. The labels are its weakest part. Two AI systems produced the registered ratings, some with earlier exposure to related outputs, and a human settled only the disagreements, which were 5 of 549 pairs in Study~1. Raters were not told which model wrote an answer, but longer answers may have given it away. About 10 labels in Study~1 and 17 in Study~2, all wrong in the same direction, would be enough for an interval to reach zero (\cref{app:review}). The AI raters are all Claude models and no human checked their labels. The LLM judge comes from another company and matches about 98\% of their labels in the two studies, but it may share their blind spots.

Our main claim also rests on one search. The 192 candidates were read on prompts from only 32 facts, and the interval for the winner's loss reaches zero. Over redraws of those facts its place from the bottom ranges from 1 to 49 in the middle 95\% of draws. The two bad edits are near copies of each other, so they count as one failure and not two. On two passage types in Study~1 the unedited model had only 12 and 13 of 104 answers right, which left little to lose. The checker missed the loss outright in only one of four comparisons. @@LIM@@ The original per-answer labels for the two registered tests were not in our records, so those tests cannot be rechecked answer by answer.

Edits will probably keep being chosen this way, because reading answers is slow. Anyone who picks an edit by an automated score should check the winner on new data with a different judge, and read some of its answers, before using it.

'''
GEM=open('gemma_tab.tex').read()
ag=env('tab:agree')
if 'AGROWS' in SL: ag=sub(ag,('on three sets of facts','on four sets of answers'),("$7 \\to 6$ & $+6.02$ $[+3.47, +8.80]$ \\\\\n","$7 \\to 6$ & $+6.02$ $[+3.47, +8.80]$ \\\\\n"+SL['AGROWS']))
fsel=env('fig:selection'); _i=fsel.index('(B) The selected edit on 97'); _j=fsel.index('\n',_i)
fsel=fsel.replace('Gray points are shifted vertically by up to a quarter of an answer so that ties can be seen.','Gray points are shifted slightly so that ties can be seen.'); _i=fsel.index('(B) The selected edit on 97'); _j=fsel.index('\n',_i); fsel=fsel[:_i]+'(B) Mean rated change of the edit that each score chooses from a random subset of the 192, read on facts left out of the choice. The dashed line removes the two edits marked in (A). Checker v2 was in use at the time, and v3 is the later version. All draws reuse the same 32 facts.}'+fsel[_j:]
D=dict(GEMMA=GEM,FIG1=fh,EQ=eq,TAB1=env('tab:scores'),PEND1=pend[0],PEND2=pend[1],FIG2=fsel,MAIN=main,FIG3=fw,FIG4=env('fig:flip'),AGREE=ag,ABS='',TEST3='',SET4='',RULE='',MAXB='two',RANGE='24 to 29',NSETS='three',ROW='',CAP='the scores for Study~2 are exploratory',LIM="The second model's answers were not stored, so every comparison of a score with a reading comes from one model, and the automated scores for Study~2 come from answers regenerated after its reviewed results were known.")
D.update({k:v for k,v in SL.items() if k!='AGROWS'})
for _ in range(2):
    for k,v in D.items(): body=body.replace('@@'+k+'@@',v)
assert '@@' not in body,re.findall('@@.*?@@',body); open('front.tex','w').write(head+body+tail)
cited=lambda t:{k for g in re.findall(r'\\cite\w*\{([^}]*)\}',t) for k in g.split(',')}|{k for g in re.findall(r'\\citealp\{([^}]*)\}',t) for k in g.split(',')}
print('citations dropped:',cited(o)-cited(head+body),'added:',cited(head+body)-cited(o))
