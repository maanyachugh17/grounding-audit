The later reviews, from the loop that started on January 1, 2027, are in `LOOP.md`. The latest scores are 6 and 5 out of 10.

# Third adversarial review

A fresh AI reviewer read only the PDF (`0d72c61`) and SciEval's call. It gave **5/10, weak reject, confidence 4/5**, and found no arithmetic errors. The fixes below are in `c6ebee8`, which has not been scored again.

| Objection | Status |
|---|---|
| The checker's miss may only be a difference in rules | **Answered.** With additions allowed, the gap stays at 6.09 points [3.21, 8.97] in Study 1 and 6.02 [3.47, 8.80] in Study 2, both on regenerated answers. Many of the wrong passes give a false value. The rule does explain most of the gap on the earlier facts, and all of the lost supporting answers in Study 1, and the paper says so |
| The judge is called both wrong and inconclusive | Fixed everywhere. The checker missed the loss and the judge was inconclusive. The paper also says the contrast between the two studies is weak |
| Straw man: strong edit, weak judge | Partly answered. The paper now says what each score would have picked, and the abstract mentions the longer answers |
| The selection result rests on one edit | Tested by redrawing the facts. The judge's pick lost correctness on left-out facts in 58% of draws. The exact rank is uncertain (1 to 49 from the bottom), and the paper says so |
| AI labels carry the claim | **Still a limit.** A third AI model agreed on 99 of 100 answers, and our raters match the published Study 2 counts (191 and 150, against 191 and 149). In Study 1 our raters passed five more unedited answers (131, against 126). No human rating is planned |
| "Preregistered" means local commits only | Fixed. The abstract says so |
| The phenomenon is known | Fixed. The paper claims a worked case only and cites two closer papers |
| The second model has no automated scores | **Open.** Its answers were not stored. The limitations say so |
| Figure 1A mixes two scales; Figure 3 hides wide halves | Fixed. The judge is out of Figure 1A, and Figure 3's caption gives the two halves |

Not done: a third suggested paper (arXiv 2606.17165) was not added, for space.

---

# Second adversarial review

A fresh AI reviewer read only the PDF and SciEval's call, before the edits below. It gave **5/10, borderline reject**, the same score as the first. It said scoring Study 2 would raise that to 6, or 7 if the scores missed the loss again, which they did not. The version now on Overleaf has not been scored. These are AI opinions, not predictions.

| Objection | Status |
|---|---|
| The hidden loss is shown on one set of facts only | Tested. Study 2 was regenerated and scored, and both scores **caught** the loss. The paper says so and limits "hidden" to Study 1. The title was changed to match |
| Two weak scores are a straw man | Fixed in text. The paper says "two cheap scores" and reports that either AI rater alone finds nearly the whole loss |
| Nobody checked the AI raters on the edited model's answers | **Open.** `earlier_facts_review/human_sheet.csv` is ready for a person |
| Much of the checker's gap is a difference in rules | Fixed. Table 2 gives both readings of the rule |
| The 99.3% agreement uses a checker revised on the same answers | Fixed. Table 2 gives both checker versions, and the claim is now the narrower one that holds in all four cases |
| The surrogate idea is already published | Fixed. Credited, and the medical line is out of the abstract |
| One edit carries the claim | Improved. All 192 candidates were read in full |
| The stopping section is a detour | Shortened. The failed replication stays stated |
| Abstract wrong about random shortening; 7.90 points not explained | Both fixed |
| Missing prior work | Five papers added. Abstracts checked, plus parts of Schultzberg (2026) |

Not done: intervals in Figures 1A and 3 (Figure 1B and Table 5 have them), and the reviewer's wish for local registrations to be mentioned in the abstract (Section 2 says it).

---

# First adversarial review

One AI reviewer read only the PDF and SciEval's call. It scored the version before these edits **5/10, leaning reject**, and found no arithmetic errors. The revised version has not been scored again. It is one AI opinion, not a prediction of the workshop's decision.

| Objection | What was done |
|---|---|
| The checker had shown the loss on earlier facts, and the main text left that out | Fixed. New Section 4.4 and Figure 4, and it is in the abstract |
| A careful team would not have shipped this edit | Fixed. The introduction now says so, and narrows the claim to "no clear change is easy to read as safe" |
| "Hidden" is tested on one set of facts only | **Open.** Needs Study 2's and Study 6's stored answers |
| No answer-by-answer comparison of the scores with the reviewers | **Open.** Needs Study 1's stored answers and labels |
| The reviewers are AI systems too | Partly fixed. Figure 1, Table 1 and the abstract say so, and Appendix B prints the rule. **Open:** exact model versions, and a human-labelled sample |
| The checker's gain on insufficient passages is unstable | Fixed. Sections 4.3 and 4.4 say so |
| The judge may simply be too imprecise | Fixed. The paper calls the checker a demonstrated miss and the judge inconclusive |
| The setup looks built to fail | Mostly fixed. Search grid printed, "ordinary workflow" and "nothing unusual" removed, baseline weakness stated |
| Random edits were never reviewed | Stated as a limit. The checker comparison with 120 random edits is added |
| "Hidden loss, measured under preregistration" overclaims | Fixed. Only the loss is called preregistered |
| The stopping section is off topic | Fixed. Three short paragraphs remain, details are in Appendix G |
| Missing prior work | Fixed. Six related papers added. Abstracts checked, not full texts |
| No concrete example | Fixed. Section 4.3 |

## What would help most (first review)

1. **Score Study 2's stored answers with the same judge and checker.** No new model answers are needed. Decide how the result will be reported before looking, label it post hoc, and report it either way.
2. **Compare the scores with the labels answer by answer for Study 1.** This gives a paired interval and shows which answers each score got wrong.
3. **Have a person blind-label about 100 Study 1 answers,** including ones the two AI systems agreed on, and report the agreement.

Files needed (not on any branch of the repo): the Study 1 and Study 2 answers and locked labels, and Study 6's if available. Do not send anything from `controls_v1`.
