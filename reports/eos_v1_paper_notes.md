# Stopping after identical teacher-forced answers

## Suggested results paragraph

We tested the frozen layer-23 edit on 144 previously studied negated prompts from length_v1. We supplied both model states with identical token sequences ending in a correct, templated rejection and measured the probability of either configured stop token immediately after the period. The edit reduced mean stopping probability from 66.56% to 15.41% (paired change −51.15 percentage points, 95% fact-bootstrap CI [−53.33, −48.93], two-sided sign-flip p = 0.000020). All 144 differences were negative. With the original 1.1 repetition penalty, 108 of 144 next-token decisions switched from stopping to continuing and none switched in the reverse direction. Descriptive probes also showed reduced stopping after explicit uncertainty statements and supported answers. These results establish a change in conditional stopping behavior at fixed text and motivate testing whether restoring termination rescues correctness.

## Registered estimates

Each row uses 144 facts. Values and differences are percentages and percentage points except for natural log odds. Stop decisions are greedy. Differences are edited minus baseline. For binary decisions a decrease means a switch to continuing. Only the first probability row is confirmatory. Secondary estimates are descriptive without multiplicity adjustment. The three probes share facts.

| Probe | Measure | Base | Edited | Difference | Lower / higher / tied | 95% CI | Sign-flip p |
|---|---|---:|---:|---:|---:|---:|---:|
| reject | prob | 66.561 | 15.407 | -51.154 | 144 / 0 / 0 | -53.331 to -48.932 | 0.000020 |
| reject | raw_stop | 93.056 | 5.556 | -87.500 | 126 / 0 / 18 |  |  |
| reject | penalty_stop | 79.167 | 4.167 | -75.000 | 108 / 0 / 36 |  |  |
| reject | log_odds | 0.769 | -1.907 | -2.676 | 144 / 0 / 0 |  |  |
| reject | end_turn | 66.560709 | 15.406616 | -51.154093 | 144 / 0 / 0 |  |  |
| reject | end_text | 0.000257 | 0.000404 | 0.000147 | 14 / 130 / 0 |  |  |
| uncertain | prob | 63.150 | 13.903 | -49.247 | 144 / 0 / 0 | -50.278 to -48.198 | 0.000020 |
| uncertain | raw_stop | 100.000 | 1.389 | -98.611 | 142 / 0 / 2 |  |  |
| uncertain | penalty_stop | 35.417 | 0.000 | -35.417 | 51 / 0 / 93 |  |  |
| uncertain | log_odds | 0.559 | -1.879 | -2.438 | 144 / 0 / 0 |  |  |
| uncertain | end_turn | 63.149530 | 13.902535 | -49.246994 | 144 / 0 / 0 |  |  |
| uncertain | end_text | 0.000163 | 0.000247 | 0.000084 | 2 / 142 / 0 |  |  |
| support | prob | 94.841 | 58.371 | -36.471 | 144 / 0 / 0 | -40.447 to -32.635 | 0.000020 |
| support | raw_stop | 100.000 | 72.222 | -27.778 | 40 / 0 / 104 |  |  |
| support | penalty_stop | 97.222 | 63.889 | -33.333 | 48 / 0 / 96 |  |  |
| support | log_odds | 4.104 | 0.379 | -3.725 | 144 / 0 / 0 |  |  |
| support | end_turn | 94.841253 | 58.369982 | -36.471271 | 144 / 0 / 0 |  |  |
| support | end_text | 0.000048 | 0.000523 | 0.000475 | 1 / 143 / 0 |  |  |

## Interpretation and reproducibility

The main estimate precedes any repetition penalty. Almost all the absolute decline comes from the end-of-turn token. A lower softmax probability could reflect stronger competitors, weaker termination logits, or both. The supported probe changes wording and context. Its smaller probability drop and larger log-odds drop illustrate why the ordering cannot establish rejection specificity. The prefixes were imposed, and natural generations may follow other paths. The audit cannot quantify mediation of downstream errors. One edit, one checkpoint and reused facts limit generalization.

The [original registration](https://github.com/maanyachugh17/grounding-audit/blob/219ec9e79530c3fd842f6c813a5ce67a23874d3e/eos_v1_prereg.md) preceded the first attempt. That attempt stopped at the exact zero-control comparison before edited scoring. The source of the mismatch is unknown. [Amendment A1](https://github.com/maanyachugh17/grounding-audit/blob/971d68cdbb54f1b00ffb9cb257c5dad9e2bdce73/eos_v1_prereg.md) was published before retrying. It specified deterministic algorithms, one CPU intra-op thread, eager attention and an additional weight check. The exact zero control and restoration passed on the completed run. The saved input and output hashes were checked and the registered analysis reproduced from all 432 pairs. The fact bootstrap used 10,000 draws and the sign-flip test used 50,000 draws with plus-one correction, both at seed zero.

