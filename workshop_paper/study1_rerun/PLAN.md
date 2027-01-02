# Rerunning Study 1 and reading its answers in full

Written January 1, 2027, before any Study 1 answer was recreated. **Post hoc and exploratory.** Approved by the authors as a second exception to "don't run experiments".

**Why.** In Study 1 (`confirm_v1`) the reviewers found a loss of 6.73 points and the checker showed none. The checker never tests for unsupported additions, so a reviewer says its miss may only be a difference in rules. The original per-answer files are not on GitHub, so this could not be tested.

**Already known.** All published Study 1 results, including reviewed counts by passage type (101/12/13 without the edit, 91/11/3 with it), and the same test on two other sets of facts: with additions allowed the checker's gap was +1.72 points [-1.03, +4.47] on the earlier facts and +6.02 [+3.47, +8.80] on Study 2. **Not known:** why any Study 1 answer failed, or what the loss is when additions are allowed. Ten of the 21 net losses were on supporting passages, where additions are the likeliest reason.

## Recreating the answers

- Frozen data, prompts, edit, decoding, 128-token limit, batch size 96 and split order (test, then holdout), with the repository's own code. Apple GPU, 32-bit, which reproduced all 582 stored earlier answers.
- One run: unedited, edit strength zero (a technical check) and the edit. No second run unless a technical check fails, which will be reported.
- Compare with 19 published numbers: distinct prompt-answer pairs (549); mean words, checker v3 rate and mean judge score for both models; and the change in checker v3 and judge for each half and passage type. Words, counts and checker must match exactly, and the judge to within 0.0001. If all match, say so. If not, list each mismatch, call it a new run, and do not apply the published labels to it.

## Reading them

Same rule, blinding and reason codes as `earlier_facts_review/PLAN.md`, one rating per distinct prompt and answer. New Claude Opus and Claude Sonnet agents rate every row, and a third settles disagreements. No human takes part, and the paper will say so. These ratings do not replace the published labels, which stay the registered endpoint.

## Analysis

95% percentile bootstraps over the 104 facts, 10,000 draws, seed 0. "Additions allowed" counts an answer that failed only for an unsupported addition (reason U) as correct.

1. Rated counts against the published ones, in total and by passage type.
2. The loss under the full rule and with additions allowed.
3. **Main test:** checker v3's change minus the reading's change, with additions allowed. Also under the full rule, and for checker v2.
4. Wrong passes and wrong fails for each model, and the reasons for (a) answers correct before the edit and failed after it, by passage type, and (b) edited answers the checker wrongly passed.

## What the paper will say

- **Main test entirely above zero:** a difference in rules does not explain all of the checker's miss in Study 1.
- **Main test includes zero:** a difference in rules may explain the checker's miss in Study 1. The abstract and Section 4 will say this, and the paper will stop calling it a miss without that qualification.
- **Loss with additions allowed not entirely below zero:** the abstract will say the Study 1 loss depends on counting unsupported additions as errors.
- If our counts differ from the published ones by more than five answers for either model, the abstract or Section 4 will say so.
- All results are reported next to each other for the three sets of facts, whichever way they fall.
