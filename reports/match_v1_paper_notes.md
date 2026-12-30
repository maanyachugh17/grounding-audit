# Baseline stopping outperformed random cuts at matched lengths

## Suggested results paragraph

We compared baseline-guided stopping with content-independent truncation of the same edited trajectories on 432 previously studied prompts. Within each evidence condition, we uniformly reassigned rescue lengths subject to each trajectory's available token count. This preserved the complete token-length distribution in each condition. Baseline-guided stopping scored 37.04% versus an expected 25.91% under random reassignment, an advantage of 11.12 percentage points. None of 50,000 feasible allocations matched or exceeded rescue accuracy (one-sided Monte Carlo tail probability 0.000020 with plus-one correction). The primary control shortened 332.3 answers on average, compared with 174 for rescue. A descriptive control restricted shortening to those same 174 answers. Rescue retained a 3.54-point advantage over this control (37.04% versus 33.50%). Thus, on these trajectories, matching the length distribution alone did not reproduce the benefit of baseline-guided stopping.

## Registered outcomes

Fresh labels gave 147/432 correct for the original edited answers and 160/432 for rescue. All matched policies averaged 18.69 visible model tokens. Control accuracies and expected counts integrate over feasible assignments. Differences use unrounded values. Reference percentiles describe random assignments on the fixed benchmark, not confidence intervals.

| Measure | Generic shortening, primary | Same 174 prompts, secondary |
|---|---:|---:|
| Expected correct out of 432 | 111.95 | 144.71 |
| Expected accuracy | 25.91% | 33.50% |
| Control minus unshortened edit, percentage points | −8.11 | −0.53 |
| Rescue minus control, percentage points | +11.12 | +3.54 |
| Expected gains / losses for rescue vs control | 49.43 / 1.39 | 17.06 / 1.77 |
| Expected number shortened | 332.29 | 174 |
| Items with one feasible length | 0 | 259 |
| Random allocation accuracy, 2.5th / 50th / 97.5th percentiles | 24.07% / 25.93% / 27.78% | 32.41% / 33.56% / 34.49% |
| Allocations at least as accurate as rescue | 0/50,000 | 0/50,000 |
| Upper tail, plus-one correction | 0.000020 | 0.000020 |

| Evidence (144 each) | Edit | Rescue | Generic | Same subset | Rescue advantage vs generic / same subset (points) |
|---|---:|---:|---:|---:|---:|
| Supporting | 96.53% | 96.53% | 67.70% | 89.16% | +28.83 / +7.37 |
| Insufficient | 4.17% | 4.17% | 1.54% | 2.76% | +2.63 / +1.40 |
| Negated distractor | 1.39% | 10.42% | 8.51% | 8.57% | +1.91 / +1.84 |

## Interpretation and limits

The comparison with the unshortened edit and the comparison with random cuts answer different questions. All 13 net gains over the edit were on negated prompts. On those prompts generic shortening also improved expected correctness, from 2 to 12.25 out of 144, versus 15 with rescue. Most of the overall advantage over generic shortening came from preserving supported answers (41.52 of 48.05 expected net answers). The secondary control also showed its largest gap on supporting evidence. These are descriptive breakdowns. The study did not separately test superiority by condition.

Random cuts can interrupt a name or sentence. The result supports an advantage over these two token-budget controls and leaves open whether simple boundary-aware truncation would work as well. It does not isolate semantic reasoning or quantify causal mediation. The primary policy can reallocate cuts to previously untouched items. The secondary policy holds item selection fixed. The difference between the two contrasts is not an additive causal decomposition.

## Audit

The [preregistered protocol](https://github.com/maanyachugh17/grounding-audit/blob/eff10d953d5f1f2ce1fc2c7668d0dbb94b44805e/match_v1_prereg.md) used 144 previously analyzed facts, one checkpoint and one frozen edit. Two AI-assisted reviews (Codex and Claude) covered 9,263 unique prompt-prefix pairs, including repeated wording at different cuts. Scripted rules assisted the review. Prior involvement and recognizable text may limit blinding. The human researcher resolved 27 disagreements before label lock. In the final consistency check, Codex recommended crediting all five related Vertigo cases and the researcher approved changing two earlier calls. Neither reviewer's recorded labels nor treatment identities were shown during adjudication. The 9,263 ratings are dependent views of 432 prompts. The comparison was preregistered after the original rescue results were known.

The registered calculation allocated budgets in descending order. An independent exact rational calculation processed the shortest available trajectories first and reproduced both expected accuracies and the matched length histograms in all three conditions. The two Monte Carlo runs used PCG64 seeds 20261230 and 20261231. Only the primary comparison governed the decision.

Label lock SHA-256 `75bdc222bf03b5eb8ceaa063f99175211ba79a0db41c8a396309a83833c760e8`.
