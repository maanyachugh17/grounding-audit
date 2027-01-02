# Study 2, scored with the judge and the checker

Post hoc and exploratory. The plan is in `PLAN.md`, written before any download or output.

**The recreated answers match.** All 14 published summaries agree exactly, including 1,172 distinct prompt-answer pairs. On the 97 earlier facts, the same setup reproduced all 582 stored answers word for word.

**Both scores caught the loss.** Change with the edit, 432 prompts, 95% intervals:

| | 24 tokens | 128 tokens |
|---|---|---|
| AI reviewers (published) | -6.25 [-8.80, -3.94] | -9.72 [-12.50, -6.94] |
| Checker v3, points | -3.94 [-5.79, -2.08] | -2.78 [-5.32, -0.23] |
| Judge, 0-to-1 scale | -0.095 [-0.127, -0.063] | -0.081 [-0.121, -0.041] |
| Checker v2, points | -0.46 [-1.16, 0.00] | +2.55 [+0.93, +4.40] |

- So the loss was hidden from both scores in Study 1 and from neither in Study 2.
- At 128 tokens both scores again rose on insufficient passages, where reviewers counted three fewer correct answers. Larger falls on negated passages outweighed that.
- Checker v2 is the older version. It gives no credit for a bare rejection, so it could not show a fall on negated passages.

Ran once on the Apple GPU, in 32-bit, with the original library versions. `answers.json` holds the answers, `scores.json` every score, and `fidelity.json` the 14 comparisons. The scripts need the two models in a folder named by the variable `S`.

## Full reading of the 128-token answers (added later)

Plan: `PLAN_RATING.md`, written after the scores above were known and before any rating. Two AI raters (Claude Opus 5.6 and Claude Sonnet 5.6) agreed on 737 of 738 distinct answers, and a third AI rater settled one. No human took part.

- 191 correct without the edit and 150 with it. The published review counted 191 and 149.
- Checker v3 still understates the loss when additions are allowed: +6.02 points [3.47, 8.80]. Checker v2: +11.34 [8.10, 15.05].
- Ratings: `ratings.csv` (SHA-256 starts `719a8591dad9e879`).
