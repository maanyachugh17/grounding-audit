# Plan, round 3. Written before computing.

A reviewer asked whether the chosen edit is still near the bottom when true additions are allowed, because the full rule fails any unsupported addition and the two bad edits are the long ones. This uses stored answers and stored labels only. No model is run.

1. Count an answer as correct if its final label is 1, or if it failed only for an addition (reason U). Recompute the unedited count, the chosen edit's count and its place among the 192, and the Spearman correlation with each score.
2. Repeat the 10,000 redraws (same seed as choose.py) and report how often each score's choice loses correctness on left-out facts under this looser rule.
3. Give the judge's correlation for the 96 edits with positive strength alone, under both rules.

What the paper will say. If the chosen edit still loses correct answers and stays in the bottom tenth, the main text says the result does not depend on the rule. If it does not, the main text and the abstract say that the bad choice depends on failing answers for additions.

## Part 2. Written before computing, after the second review of round 3

Stored answers and stored labels only. No model is run.

4. Why the judge chose this edit. Split the chosen edit's judge gain on the 96 selection prompts by passage type, and by whether the unedited and the edited answer pass the rating. Report it whatever it shows.
5. Is the judge's ranking sensible on facts it did not see? In 2,000 random halves of the 32 facts, correlate the judge's change on one half with the rated change on the other half, in both directions. The abstract says the judge ranked the edits sensibly only if the middle 95% of these halves lies above zero. Otherwise it says that this was true on the same answers only.
6. The change by passage type for the checker, the judge and the raters on all four sets of facts, in one table.
7. The change in rated correctness by relation in Studies 1 and 2, to see whether one topic drives the loss.

## Part 3. Added after seeing that the judge's split-half correlation is about zero

This part was not planned before that result. It asks whether the cause is the judge or the size of the selection set. Same halves as in step 5.

8. Correlate the rated change on one half with the rated change on the other. If this is also near zero, no score could rank these edits from so few facts, and the paper says so.
9. Use the ratings themselves to choose, in the 10,000 redraws of choose.py, and report how often that choice does harm on left-out facts.
