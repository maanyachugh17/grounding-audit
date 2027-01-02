# How often does choosing by a score pick a harmful edit?

Written before computing. Post hoc and exploratory, from the 192 rated candidates on 96 prompts (32 facts). Known already: the judge's pick is second worst, and the planned correlations.

1. **Other choosers.** The edit that checker v3 and checker v2 rank first, and the judge's first choice after dropping edits whose mean answer is over 1.5 times the unedited length. For each: its rated change. The chosen edit's rank under v3. Ties are averaged over all tied edits.
2. **Resampling.** 10,000 draws of 32 facts with replacement, seed 0. In each draw choose the top edit by a score on the drawn facts, and take its rated change on the facts left out. Ties are averaged. Report for the judge, the judge with the length limit, v3 and v2: how often the pick's rated change on the left-out facts is below zero, and its mean, in points. Also how often the judge picks one of the two long-answer edits.
3. **Rank of the chosen edit.** Its rank from the worst in each draw, as a 95% range.

The 1.5 limit was suggested after seeing that the two bad edits write long answers, so it is a hindsight rule and the paper must say so.
