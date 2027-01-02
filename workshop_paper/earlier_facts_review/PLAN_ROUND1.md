# Three reanalyses suggested by a reviewer

Written January 1, 2027, before computing any of them. They use only stored answers and ratings. No model is run and no answer is rated again. They are exploratory, and we already knew the results in PLAN_192_EDITS.md and PLAN_SELECTION.md.

**A. Does more choice help or hurt?** For n in 1, 2, 5, 10, 20, 50, 100 and 192, draw n of the 192 edits without replacement, 10,000 times. Keep the edit with the highest mean judge score on the 96 prompts, averaging over ties. Report the mean judge change of the choice, its mean rated change, and the share of choices that lowered rated correctness. Do the same for checker v2 and v3 beside it.
- If the judge's rated change falls as n grows while its judge score rises, the paper says that more choice made this judge's pick worse on these prompts.
- If the rated change rises or stays flat until n is near 192, the paper says the harm comes from two particular edits and that picking by the judge was helpful or neutral at smaller n.
- Either way, the paper says that these are the same 96 prompts and that candidates are related.

**B. A fair baseline for the 58%.** In the 10,000 redraws of the facts already used, report how often an edit picked at random from the 192 loses correctness on the facts left out, and its mean change there. This replaces the comparison with a coin flip.

**C. Do undeserved passes come from any edit?** For the unedited model, the selected edit and the four rated random edits on the 97 earlier facts, count the answers that checker v3 passes and the raters fail, under the full rule and with additions allowed. If the random edits also show a clear rise, the paper cannot say that the problem belongs to this edit.

Every result is reported in Appendix D, and the main text is changed to match.

**Added after seeing A, before computing these two.**

**A2. On facts left out.** Repeat A, but in each of the 10,000 draws also redraw the 32 facts with replacement, choose on the redrawn facts, and read the rated change on the facts left out.

**A3. Without the two long-answer edits.** Repeat A for the judge after removing the two edits whose answers averaged about 28 words. This shows how much of the drop comes from them. Both are reported whichever way they fall.
