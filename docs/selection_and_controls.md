# Exploratory selection landscape and matched-control audit

Source inputs are the original, committed arc_v2 selection candidates, baseline generations, audit report and subsequent metric reanalysis. Git blob identities are pinned by `analyze_selection.py` and rechecked on each run. No new inference, labels or candidate selection occurred.

## Selection landscape

- 192 candidates, 96 selection examples (32 facts).
- The base recorded judge score is 0.346 and original checker-v2 correctness is 35.42%.
- Judge-selected L23_a8_k64 scores 0.409 (a +0.063 selection-stage difference) but checker-v2 correctness is **also 35.42%**.
- 117 of 192 candidates improve the recorded judge relative to base. Of these, 57 (48.7%) do not improve checker-v2 correctness; 60 improve both. Eighty-two candidates improve checker-v2 correctness regardless of judge.
- One candidate, L13_a8_k64, maximizes the recorded checker at 38.54%, with recorded judge 0.372. This is an *in-sample oracle description*, not a proposed new winner or independently validated improvement. Do not substitute it for the frozen intervention.
- Across the shared grid, Spearman rank correlation between judge and checker-v2 accuracy is 0.317; checker-v2 accuracy has only six distinct values. No inferential p-value: candidate scores are dependent and computed on the same facts.

The checker is a flawed heuristic, especially on contradicting contexts. These are descriptive discrepancies between two instruments, not ground-truth accuracy claims.

## Perturbation-matched controls

There were 30 edits from each of four random families. The saved targeted perturbation has Frobenius norm 3.575627565; all 120 control norms agree to within 4.77e-7 absolute. This is a strong numeric check on equal perturbation size, not evidence of equal functional disruption.

The original test target's judge change (−0.0614, 95% fact-bootstrap CI [−0.1342,+0.0050]) is below the smallest observed judge effect in each of the four control families. This is descriptive; the interval crosses zero, the test comparison is conditional on the selected edit, and controls were not ourselves optimized on the selection set. On holdout, target judge change is +0.0166 [−0.0552,+0.0899], below the random-direction mean (+0.0258). Holdout checker-v2 correctness change (−0.0333) is below all four families' observed minima. This supports the need for the independently specified human endpoint, not an assertion of causal harm.

## Correct interpretation of ongoing random-search audit

The 30 search repetitions draw 192 candidates from the same pool of 1,440 and can select the same winner repeatedly. Their descriptive tail fraction, stored as `p_rank`, is **not** a calibrated 30-independent-trial hypothesis test; overlapping draws and duplicated winners share data. The 7 disjoint 192-candidate blocks are a complementary lower-power check, not equivalent to 30 independent replicates. Even disjoint blocks reuse selection and evaluation facts and compare a deterministic exhaustive targeted grid to random grid draws; exchangeability of targeted and random winners is unestablished. Report empirical fractions and distributions, number of unique winners, disjoint-block results, and these limitations; do not interpret the legacy rank number as a formal significance claim.

Randomly chosen directions follow the same edit rule and broad hyperparameter grid, but not exact per-candidate Frobenius norm matching (unlike the four single-edit control families) or a single exhaustive grid traversal. Describe this as candidate-count/budget-matched, not a strict compute/norm-matched randomized trial. No changes to completed output or the laptop search configuration are required.

## Figures

- `figures/arc_v2/selection_controls.pdf`: panel A is the 192-candidate proxy/checker selection landscape; panel B compares held-out targeted judge effects (paired fact-bootstrap 95% CIs) with the empirical min–max ranges and means of the 30 controls per family. These two interval types are deliberately distinct.
- `figures/arc_v2/condition_effects.pdf`: pooled held-out conditional judge and checker-v2 effects, paired fact-bootstrap 95% intervals. All three conditions and both metrics are retained; this is exploratory. Scores and correctness proportions share the 0–1 scale but are not measurements of the same quantity.

Reproduce from the repository root: `python analyze_selection.py`. JSON report and both PDF/PNG figures are generated without importing any model.
