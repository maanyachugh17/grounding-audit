# Trajectory replay on locked Qwen outcomes

[Frozen protocol and code](https://github.com/maanyachugh17/grounding-audit/blob/094139e3c0880de6db8942ccdaa652aa1d36412c/trajectory_v1_prereg.md) · branch research/trajectory_v1 · tag prereg/trajectory_v1

## Suggested results paragraph

We preregistered a retrospective replay analysis after inspecting the original labels and some scripted probe results. Across 864 model–prompt observations from 144 shared facts, 28 edited answers became correct under baseline stopping. We compared the drop in summed EOS probability at two prefixes, a condition-specific script and the edited answer through its first punctuation boundary. The natural prefix ranked rescue gains with an AUROC of 0.660 versus 0.633 for the script (paired difference +0.028, 95% fact-cluster bootstrap interval −0.100 to +0.145). The comparison did not establish a natural-prefix advantage. Full edited response length reached 0.812 descriptively. This retrospective baseline requires observing the completed response.

## What was measured

The scorer compared each gain to each nongain within the same checkpoint and evidence condition, with half credit for ties. It pooled the 3,666 comparisons, which share observations. The paired bootstrap resampled the same facts across checkpoints and conditions, with 10,000 valid draws. We verified the input seals, recomputed AUROCs via ranks, and independently reconstructed the interval from fact-pair weights. The original locked labels and preregistered experiments remain unchanged.

| Checkpoint and condition | Gains / 144 | Eligible pairs | Script | Natural | Full length |
|---|---:|---:|---:|---:|---:|
| Qwen2.5 negated | 13 | 1,703 | 0.677 | 0.705 | 0.935 |
| Qwen3.5 insufficient | 14 | 1,820 | 0.575 | 0.598 | 0.740 |
| Qwen3.5 negated | 1 | 143 | 0.832 | 0.930 | 0.262 |

Neither supporting cell nor Qwen2.5 insufficient had gains, so their gain AUROCs are undefined. Two Qwen3.5 supporting answers lacked a punctuation boundary and used the full answer. The earlier 0.849 length result concerned 37 selected Qwen2.5 regressions. The present study uses all within-cell gain versus nongain comparisons.

## Secondary rankings

| Signal | Rescue gain | Forced stop | Edit harm |
|---|---:|---:|---:|
| Full edited length | 0.812 | 0.828 | 0.743 |
| Natural prefix length | 0.417 | 0.483 | 0.634 |
| Scripted probability drop | 0.633 | 0.673 | 0.531 |
| Alternate scripted probability drop | 0.490 | 0.622 | 0.433 |
| Natural probability drop | 0.660 | 0.740 | 0.575 |
| Equal-token natural probability drop | 0.414 | 0.392 | 0.523 |
| Equal-token scripted probability drop | 0.633 | 0.686 | 0.532 |
| Natural decision margin drop | 0.476 | 0.597 | 0.411 |
| Scripted decision margin drop | 0.454 | 0.581 | 0.418 |
| Natural greedy decision drop | 0.674 | 0.804 | 0.588 |
| Scripted greedy decision drop | 0.564 | 0.532 | 0.562 |

Descriptive comparisons only. Equalizing token count can truncate a thought before an answer is complete. The equal-token result cannot isolate wording from semantic completeness. Both types of prefix were replayed by teacher forcing. This was a test of prefix selection at one position, not a test of every position on a trajectory.

## Descriptive follow-up on the missing condition

On Qwen3.5 insufficient-evidence prompts the scripted uncertainty prefix yielded mean raw EOS probabilities of 26.28% before the edit and 7.93% after it. At the first natural boundary the corresponding values were 2.02% and 0.98%. Neither anchor showed a switch in the penalized greedy stop decision on any of 144 prompts. The original online gate nevertheless forced 54 stops in that condition and gained 14 correct answers. In contrast, on Qwen2.5 negated prompts the natural anchor captured 11 gains among 33 stop-to-continue switches. These counts are descriptive follow-ups, not new success criteria.

## Interpretation

The intervention result and the probe result answer different questions. The earlier length controls compare stopping policies. Ranking gains by completed answer length does not show that generic shortening would recover them. A useful next diagnostic would locate the first stop disagreement across all prefixes, compare it with sentence boundaries and independently adjudicated answer completeness, and measure how often shortening at that point helps. Replaying the same decision rule to reconstruct an override is descriptive, not independent prediction. For a prospective prediction claim, freeze features that are available before intervention and evaluate on new facts. Keep the failed cross_v1 joint test and this inconclusive primary contrast visible.
