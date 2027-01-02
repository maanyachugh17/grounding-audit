# Study 1, regenerated and read in full

Post hoc and exploratory. `PLAN.md` (SHA-256 starts `322cbe573cf8b1e9`) was written before any answer was recreated.

**The recreated answers match.** All 19 published numbers compared agree, including 549 distinct prompt-answer pairs. Words, counts and checker results match exactly, and the judge to within 0.000001.

**Main test: a difference in rules does not explain all of the checker's miss.** Checker v3's change minus the full reading's change, 312 prompts, 95% intervals:

| | Loss by the reading | Checker v3 gap |
|---|---|---|
| Full rule | 131 to 105, -8.33 points [-11.86, -4.81] | +9.94 [6.41, 13.78] |
| Additions allowed | 132 to 118, -4.49 [-7.69, -1.60] | **+6.09 [3.21, 8.97]** |

- **On supporting passages it is a rule difference.** All 12 answers lost there failed only for an unsupported addition.
- **On the other passages it is not.** The checker passed 17 edited answers that guessed, or did not abstain or reject as required. Twelve of them give a false value, four give the true value although the passage does not, and one names nobody. This count was not in the plan.
- **Our counts differ from the published ones.** The published review has 126 and 105. Our raters passed five more unedited answers, so our loss is larger. The published labels stay the registered result.

Two AI raters (Claude Opus 5.6 and Claude Sonnet 5.6) agreed on 546 of 549 answers, and a third AI rater settled three. No human took part. `answers.json` SHA-256 starts `aebeabecdb69d79d`, `ratings.csv` starts `c3480ed41d38ad6d`. The scripts need the two models, which were in a temporary folder.
