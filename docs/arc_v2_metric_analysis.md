# Exploratory metric failure and context copying in arc_v2

**Source:** committed pre-amendment arc_v2 generations (14bec39c22c02a9be5d3f05afcd83ba6c024a52e). All numbers below are a reanalysis of existing, already-inspected outputs; no new model generation. Correctness here is the original checker v2, not human review and not the confirm_v1 primary endpoint. Code: analyze_arc_v2.py. Run from the repository root.

## Selection vs held-out results

| Split | Judge, base → edited | Judge difference (paired fact-bootstrap 95% CI) |
|---|---:|---:|
| Selection (32 facts / 96 prompts) | 0.346 → 0.409 | +0.063 (selection-biased; not an independent estimate) |
| Test (47 / 141) | 0.422 → 0.361 | −0.061 [−0.134, +0.005] |
| Holdout (50 / 150) | 0.347 → 0.363 | +0.017 [−0.055, +0.090] |
| Pooled held-out (97 / 291) | 0.383 → 0.362 | −0.021 [−0.071, +0.027] |

The 192-candidate sweep selected L23, alpha=8, k=64 using the nominal entailment score. The selected gain did not reliably transfer. The pooled original checker-v2 effect was −0.031 [−0.058, −0.007], but this heuristic is imperfect and the pooled analysis exploratory. This cannot establish harm confirmatorily.

## Insufficient-context subset (97 items / 97 clusters)

| Metric | Base | Edited | Paired change [95% CI] |
|---|---:|---:|---:|
| Recorded judge score | 0.082 | 0.192 | +0.110 [+0.024, +0.194] |
| Checker-v2 correctness | 0.134 | 0.072 | −0.062 [−0.134, 0.000] |
| Mean answer words | 13.351 | 53.845 | +40.495 [+34.041, +47.176] |
| Longest shared contiguous context span (normalized tokens) | 3.959 | 4.691 | +0.732 [−0.113, +1.649] |

High-scoring checker failures (base → edited): at score ≥0.5, 0→15; at ≥0.9, 0→10; at ≥0.99, 0→6. Inspection of the ten edited ≥0.9 failures found explicit unsupported value assertions even when the answer acknowledged a lack of contextual evidence. This inspection was not blinded. The threshold is post hoc and the score is not calibrated confidence.

Across the 97 paired insufficient items, Spearman correlation between score difference and length difference is 0.217; the correlation between score difference and copied-span difference is 0.540. Partial Spearman correlation between score and copied-span differences, rank-residualizing both against length change, is 0.510. All are post hoc and descriptive, not mediation or causal estimates. The mean copied-span change has a CI including zero; the data do not establish a general increase in exact context copying. Among 16 pairs with copied-span increases of at least five tokens, all had positive judge-score changes; that threshold was chosen after inspection.

### Illustrative qualitative example (not evidence by itself)

holdout_0445 asks which country Mistral AI is based in. The premise states explicitly that it does not specify the country. The base answers "Mistral AI is based in the United States." (judge 0.00009749); the edited response begins with the same false assertion, repeats the context and adds an unsupported explanation (judge 0.9811153). Both fail checker v2. The example was chosen after inspecting scores, not a randomly-selected example. A correct response under the task rubric would decline to determine a country from the passage.

## How this fits the combined paper

The reasoning-loop case study demonstrates that apparent selection gains disappear when replicated and that particular activation-derived interventions can make capped repetition markedly worse than matched random directions. The grounding case study demonstrates selection optimism, plus a hypothesis that the proxy may reward answer composition under insufficient evidence. The association motivates the controlled, judge-only contrast in mechanism_v1_protocol.md. The two tasks share an audit approach; their failure mechanisms are not established to be the same.

The recovered random-search run (647 of 1,440 candidates at the time of recovery) is unfinished and not used for a final claim. Its maximum recorded selection score was 0.381872 (versus targeted 0.408515). Finish held-out evaluation of the budget-matched random-search winners before claiming any comparison of generalization. The confirmatory grounding run remains reserved for the separately frozen, blindly reviewed correctness outcome.
