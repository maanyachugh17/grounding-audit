# Shortening answers reduced the penalty from the frozen edit

## Suggested results paragraph

We evaluated the previously selected sparse edit (layer 23, α = 8, k = 64) on Qwen2.5-0.5B-Instruct using 432 prompts covering 144 new facts. With a shared budget of 24 new tokens, the edit reduced reviewed correctness from 188/432 (43.52%) to 161/432 (37.27%). The paired difference was −6.25 percentage points (95% fact-clustered bootstrap CI [−8.80, −3.94], two-sided sign-flip p = 0.000020). The interval met the preregistered criterion for harm. At the original 128-token budget, the difference was −9.72 points. Shortening the visible responses narrowed the gap by 3.47 points (paired 95% CI [+1.62, +5.32]). A sensitivity analysis that displayed equal numbers of words for each pair still yielded a −6.71-point difference (95% CI [−10.19, −3.47]). These results indicate that the observed penalty depends partly on how much output is evaluated and persists under both length constraints.

## Full paired results

Differences are edited minus base. Losses and gains count correct-to-incorrect and incorrect-to-correct transitions. Each view covers the same 432 prompts.

| View | Base correct | Edited correct | Difference (pp) | 95% CI (pp) | Sign-flip p | Losses / gains | Mean words, base / edited |
|---|---:|---:|---:|---:|---:|---:|---:|
| 24 tokens, primary | 188 (43.52%) | 161 (37.27%) | −6.25 | [−8.80, −3.94] | 0.000020 | 28 / 1 | 10.54 / 14.09 |
| 128 tokens | 191 (44.21%) | 149 (34.49%) | −9.72 | [−12.50, −6.94] | 0.000020 | 43 / 1 | 10.72 / 30.74 |
| Equal visible words | 174 (40.28%) | 145 (33.56%) | −6.71 | [−10.19, −3.47] | 0.000300 | 42 / 13 | 10.39 / 10.39 |

The preregistered secondary interaction was the 24-token difference minus the 128-token difference, computed within each fact. The positive interval and negative long effect meet the descriptive attenuation rule (p = 0.000840). The deficit narrowed from 42 to 27 answers. The edited model gained 12 correct responses overall under the cap, while the base model lost three. The 15-answer narrowing therefore includes deterioration in the baseline. It cannot all be attributed to improved edited answers.

## Breakdown by evidence in the passage

Each cell gives base → edited correct counts out of 144, then the percentage-point difference.

| Context | 24 tokens | 128 tokens | Equal visible words |
|---|---:|---:|---:|
| Supporting | 141 → 138 (−2.08) | 143 → 141 (−1.39) | 130 → 121 (−6.25) |
| Insufficient | 9 → 6 (−2.08) | 9 → 6 (−2.08) | 9 → 6 (−2.08) |
| Negated distractor | 38 → 17 (−14.58) | 39 → 2 (−25.69) | 35 → 18 (−11.81) |

Negated distractors account for 21 of 27 net losses at 24 tokens and 37 of 42 at 128. These prompts rule out one candidate without supplying the true value. The rubric accepts an explicit rejection or a justified abstention and rejects unsupported alternatives. This pattern motivates a follow-up on responses to negative evidence. No formal condition interaction was preregistered. Both systems seldom abstained correctly on insufficient passages, leaving little room for further declines.

## Methods, limitations and disclosure

- Each fact contributed three prompts. The analysis averaged paired binary differences within facts, then resampled 144 whole facts 10,000 times. Two-sided sign-flip tests used 50,000 draws with a plus-one correction. Both used seed 0. Only the 24-token comparison was primary. Secondary intervals and p-values are descriptive and unadjusted.
- The 24-token view was decoded from the first 24 generated IDs of each greedy sequence, stopping earlier at EOS. The 128-token view used the full available sequence. These are dependent views. The shared cap shortened 16 base and 196 edited responses. Zero base and 14 edited responses reached 128 tokens.
- The equal-word view used the smaller of each pair's two short-view word counts. Matching shortened 38 base and 245 edited answers. The cutoff depends on both outputs and can remove required content. Three adjudicated disagreements concerned cutoffs. The analysis cannot isolate a causal mediation effect or quantify the fraction of harm caused by verbosity.
- Two AI reviewers (Codex and Claude) labeled 1,172 unique blinded prompt–answer pairs. They agreed on 1,168. A human resolved the remaining four with AI assistance interpreting the rubric before lock. Visible wording can partially reveal truncation. The labels measure compliance with the supplied context, including abstention and unsupported additions. They are not a fully human-rated measure of general factual accuracy.
- The prior confirm_v1 study motivated this design. The new dataset uses different topics. Estimate attenuation within length_v1 only. Limit the claim to this model, edit, prompt family and synthetic benchmark. The study does not establish the same effect for other edits or superiority to random controls.

[Preregistered protocol](https://github.com/maanyachugh17/grounding-audit/blob/e9b206b51943aceb6e8a5a8d7c5882026ef307e9/length_v1_prereg.md) · Label lock SHA-256 `1b95058357795faf01bb1a8c18c14da44ee8b4d35b0a36edc02ca36ef332e8a5`

The locked decisions, counts, paired intervals, sign-flip tests and truncation summaries were independently checked against the original review sheets and outputs without regenerating answers.
