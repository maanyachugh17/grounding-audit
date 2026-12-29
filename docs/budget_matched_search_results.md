# Completed arc_v2 budget-matched search: reported aggregate results

Source: laptop run `runs/arc_v2/search_report.json` pasted by the author after reporting 1,440 lines in `search_candidates.jsonl`. JSON recovered from the pasted report into `runs/arc_v2/recovered_search_report.json`; this is not a byte-identical copy of the original file. Raw candidates, selection indices and held-out generations remain unverified independently. Preserve and upload the original artifacts rather than rerun or reselect. `python analyze_search.py` validates summary counts, targets, means and extrema against the arrays and generates an analysis JSON plus PDF/PNG.

The frozen L23_a8_k64 targeted edit is compared to 30 draws of 192 candidates from one 1,440-candidate random pool, plus seven disjoint full blocks of 192. The report counts 17 distinct random winners across both sets of comparisons; overlaps and reused evaluation facts preclude treating 37 rows as 37 independent experiments.

| Outcome | Target | Mean of 30 draws [range] | Mean of 7 blocks [range] |
| --- | ---: | ---: | ---: |
| Selection judge score (base 0.34595) | 0.40851 | 0.37763 [0.37106, 0.38241] | 0.37593 [0.37193, 0.38241] |
| Test judge delta | -0.06143 | -0.00005 [-0.00740, 0.01455] | -0.00087 [-0.00740, 0.01455] |
| Holdout judge delta | +0.01661 | +0.00944 [-0.00029, 0.01973] | +0.01440 [+0.00017, 0.02580] |
| Test checker-v2 accuracy delta (pp) | -2.837 | +0.071 [0.000, +0.709] | -0.101 [-0.709, +0.709] |
| Holdout checker-v2 accuracy delta (pp) | -3.333 | -0.089 [-0.667, 0.000] | 0.000 [-0.667, +0.667] |

The target exceeds every reported search winner on the selection judge score but falls below every reported search winner's test judge delta and both held-out checker-v2 deltas. Holdout judge delta exceeds 24/30 draw winners and 4/7 block winners, so do not claim it is worse on every metric. No formal p-values from repeated draws; the legacy rank quantities are descriptive. The correction endpoint is an imperfect checker, not independent human ground truth; confirmation remains pending. This is not proof of learned-direction harm or universal proxy failure. The random search matches candidate count and grid support but not exact compute, individual edit norm or exhaustive grid allocation.
