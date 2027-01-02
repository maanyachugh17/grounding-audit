# What the ratings show

Exploratory. AI raters only, no human. Ratings are in `ratings.csv` (SHA-256 starts `4b4d3a5c5c38`) and the plan is in `PLAN.md`.

| 291 prompts, 97 earlier facts | Unedited | Edited | Change, points [95% CI] |
|---|---|---|---|
| Full AI reading | 125 | 89 | -12.37 [-16.49, -8.59] |
| Checker | 127 | 109 | -6.19 [-9.97, -2.41] |
| Judge (mean score) | 0.383 | 0.362 | -0.021 [-0.071, +0.027] on its 0-to-1 scale |

- The two raters agreed on 682 of 689 rows. The net loss is 35, 34 or 36 answers depending on whose ratings are used.
- The checker agreed with the reading on 99.3% of unedited answers and 90.4% of edited ones.
- Of 39 answers lost, 12 failed only for an unsupported addition.
- The four random edits changed correctness by -3.44 to +0.69 points.

Three analyses were added after seeing these results, and the paper says so: allowing additions (-7.90 [-11.68, -4.12]), the judge's averages for failing answers (0.006 before, 0.113 after), and the earlier checker version.

The authors chose not to rate `human_sheet.csv` themselves. A third AI model (Claude Haiku) rated it instead and agreed with the final labels on 99 of 100 (kappa 0.98), stricter on the one difference. This is an AI check, not human validation. Ratings: `ratings_third_model.csv`.

## All 192 candidate edits

Same rule, 517 distinct answers, raters agreed on 515. The judge's favorite went from 38 to 33 correct of 96, second worst of the 192. The worst is the same edit with half the columns, which the judge ranked third. Overall the judge's ranking tracked the reading (Spearman 0.64 [0.30, 0.87]). Ratings are in `ratings_192_edits.csv`.

The checker finding was narrowed after a second review. See `CHANGES.md`.

## Reanalyses suggested in review round 1 (January 1, 2027)

Plan in `PLAN_ROUND1.md`, code in `round1.py` and `round1b.py`, numbers in `round1_results.json` and `round1b_results.json`.

- On the 96 selection prompts the judge's choice gains about one point when it picks from 10 edits and loses 5.21 when it picks from 192, while its own score rises throughout.
- That early gain is not real. On facts left out, the judge's choice never gains, and it gets steadily worse as the number of edits grows.
- Without the two long-answer edits, more choice helps on the selection prompts. The whole drop comes from those two edits.
- An edit picked at random loses correctness on left-out facts in 20% of redraws, against 58% for the judge's choice.
- The checker passes 24 failing answers from the chosen edit, 2 from the unedited model and 2 to 5 from the four random edits.
