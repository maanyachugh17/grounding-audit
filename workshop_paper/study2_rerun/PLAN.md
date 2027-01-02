# Rerunning Study 2 to score it with the judge and the checker

Written January 1, 2027, before any model was downloaded or any answer recreated. **Post hoc and exploratory.**

**Why.** Study 2 (`length_v1`) found a reviewed loss of 6.25 points at 24 tokens and 9.72 at 128, but reported no automated scores. Two reviewers said the paper's "hidden loss" rests on one set of facts. The original answers are not on GitHub.

**Already known.** Every published Study 2 result, including the loss by passage type, and all judge and checker results on other facts. **Not known:** any judge or checker score on Study 2. One reviewer predicted the checker would catch this loss, because most of it is on negated passages.

## Setup

- Frozen data, prompts, edit, decoding, 128-token limit, batch size 96 and split order, using the repository's own code, unchanged. Model revision and weight fingerprint are checked against `length_v1.json`.
- The original ran on an Intel GPU. This Mac is different hardware, so some answers could differ.
- **Choosing the device.** First recreate the 97 earlier facts for both models on the CPU and on the Apple GPU, in 32-bit, and compare with the stored answers. Use whichever matches more answers exactly, and the CPU if tied. Also rescore the stored answers and compare with the stored judge scores.
- Then run Study 2 once: unedited, edit strength zero (a technical check) and the edit. No second run, unless a technical check fails, which will be reported.

## Do the recreated answers match the originals?

Compare 14 published numbers: answers over 24 tokens (16 and 196), reaching 128 (0 and 14), shortened for matching (38 and 245), mean words in all three views for both models, the number of distinct review rows (1,172) and the 432 prompts. If all match exactly, say "the recreated answers match every published summary of the originals". If not, list each mismatch and call it a new run of the same frozen model. The published reviewed labels then apply to the originals only.

## Analysis

Change is edited minus unedited over 432 prompts. Intervals are 95% percentile bootstraps over the 144 facts, 10,000 draws, seed 0, from the repository's `gstats`.

1. **Headline:** change in checker v3 and in the judge at **24 tokens**, the length of Study 2's registered endpoint.
2. The same at 128 tokens, which is how Study 1 was scored. Reported with equal prominence.
3. Both scores by passage type, and checker v2, as secondary results.

A loss counts as hidden from a score by the paper's existing definition: the reviewed interval is entirely below zero and the score's interval is not.

## What the paper will say

- Both scores' results at both lengths go in the abstract or the main results, whichever way they fall.
- If a score's interval is entirely below zero, the paper says that score **caught** the loss in Study 2, and every claim that the loss is hidden is limited to Study 1.
- If it includes zero, the paper says the loss was hidden from that score again, and gives the largest fall the interval still allows.
- If the scores or lengths disagree, all four results are stated and no single one is used to sum up.
