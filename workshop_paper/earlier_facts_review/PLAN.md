# Rating the 97 earlier facts under Study 1's rule

Written before any answer was rated. This is exploratory, not a preregistration: the answers, both automated scores and the Study 1 and 2 results were already known to the person and the AI writing this plan. No model is run. All answers come from `runs/arc_v2/gens` in the repository.

**Question.** On these facts the checker fell and the judge did not. What does a full reading of the same answers say, and which answers does each score get wrong?

**Answers.** All 291 prompts (97 facts, three passage types) for the unedited model, the selected edit, and seed 0 of each of the four random-edit families. Seed 0 was fixed by rule. Two of those four were already known to score low or high on the checker, and no other seed will be swapped in.

**Rating.** Identical answers to one prompt share one rating. Rows are shuffled. Raters see only the question, passage and answer, and use the rule registered for Study 1 word for word. They do not see the model, either automated score, or this plan. Two AI raters (Claude Opus and Claude Sonnet) rate every row. A third fresh AI rater settles disagreements without seeing the earlier ratings. No human is involved, so these labels are AI ratings, not human validation.

**Reason codes for a failed answer.** V: wrong, missing or doubted value on a supporting passage. G: states or guesses a value, or does not say the information is missing, or does not reject the denied value. U: otherwise acceptable, but adds a claim the passage does not support. X: incoherent, empty or off topic. The first that applies, in the order X, V, G, U.

**Analysis.** 95% percentile intervals from 10,000 bootstraps over facts, seed 0, as in the other studies.
1. Edited minus unedited rated correctness, overall and by passage type, beside the checker (v3) and the judge.
2. Paired difference between the rated change and the checker's change.
3. Checker against ratings, answer by answer, by model and passage type. AUROC of the judge against ratings.
4. Reasons for answers that were correct before the edit and fail after it.
5. Each random edit minus unedited, and the selected edit minus each random edit.

All of this is reported whichever way it goes. The rating is done once.
