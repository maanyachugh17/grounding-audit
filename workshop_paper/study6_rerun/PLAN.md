# Rerunning Study 6 on the second model, then scoring and reading its answers

Written January 1, 2027, before the second model was downloaded or any of its answers recreated. **Post hoc and exploratory.** Approved by the authors as a third exception to "don't run experiments".

**Why.** Every comparison of a cheap score with a full reading in the paper comes from Qwen2.5-0.5B-Instruct. Study 6 (`cross_v1`) put the same edit recipe into Qwen3.5-0.8B, and reviewers again counted fewer correct answers: 297 to 274 of 432, -5.32 points [-8.33, -2.55]. No automated score was ever published for it, and its answers are not on GitHub.

**Already known.** All published Study 6 and 7 results, including reviewed counts by passage type (supporting 144/144, insufficient 109/91, negated 44/39), and every result on the first model. **Not known:** anything the checker or the judge says about the second model's answers, and why any of them failed.

**What this cannot show.** The facts are Study 2's 144, so this is a second model, not new facts. The edit was not picked by the judge here. Its direction was refitted on this model and its settings were carried over. So this tests whether the cheap scores notice a loss, not whether choosing by them causes one.

## Recreating the answers

- Model `Qwen/Qwen3.5-0.8B`, revision `2fc06364715b967f1860aea9cf38778875588b17`, weights fingerprint `95b8d181f95b3d9b`, token inputs equal to `cross_v1_inputs.json`.
- The repository's own code (`cross_v1.py`, `rescue_v1.py`) with one change: the device name, from Intel to Apple GPU. 32-bit, batches of eight in the original order, 128-token limit. Direction refitted on the same 84 diagnostic prompts, layer 23, strength 8, 64 columns.
- All three arms (unedited, edited, rescue), because the published counts cover all three. One run. No second run unless a technical check fails, which will be reported.
- Compare with these published numbers, fixed now:
  - Nine from Study 6's generation: 832 distinct prompt-answer pairs; mean tokens and answers at the limit for each arm; forced stops (112) and continuations (3).
  - Seven from Study 7, built from every shortened version of the edited answers: 429 eligible prompts; 10,860 distinct shortened texts; mean length 45.3986; 37 and 324 prompts with one feasible length; 304.00033 and 112 expected shortened.
  - Eighteen from the stopping probes: for each of three probes and two models, the mean stopping probability, the raw stop rate and the penalized stop rate.
- Counts and lengths must match exactly, and probabilities to within 0.0001. If all match, say so. If not, list each mismatch, call it a new run, and do not attach the published labels to it.

## Scoring and reading them

- Checker v3, checker v2 and the judge, unchanged, on the unedited and edited answers.
- Same rule, blinding and reason codes as `earlier_facts_review/PLAN.md`, one rating per distinct prompt and answer. New Claude Opus and Claude Sonnet agents rate every row, and a third settles disagreements. Raters are not told that this is another model. No human takes part, and the paper will say so. The published labels stay the registered endpoint.
- Rescue answers are neither scored nor read. They are recreated only for the comparison above.

## Analysis

95% percentile bootstraps over the 144 facts, 10,000 draws, seed 0. "Additions allowed" counts an answer that failed only for an unsupported addition (reason U) as correct.

1. Change in checker v3 and in the judge, overall and by passage type, beside the published reviewed change.
2. Rated counts against the published ones, in total and by passage type.
3. **Main test:** checker v3's change minus the reading's change, with additions allowed. Also under the full rule, and for checker v2.
4. Wrong passes and wrong fails for each model, the reasons for them, and how many wrong passes give a false value.

## What the paper will say

- **Main test entirely above zero:** the checker also understates the loss on a second model.
- **Main test includes zero:** the gap did not clearly repeat on a second model. The abstract or Section 4, and the limitations, will say so.
- **Main test entirely below zero:** the checker overstated the loss on the second model. The abstract and Section 4 will say so, and the paper will not call understatement a general pattern.
- **The judge's or checker's average falls with an interval below zero:** say that this score caught the loss there.
- If our counts differ from the published ones by more than five answers for either model, the abstract or Section 4 will say so.
- All results are reported next to the three other sets, whichever way they fall.
