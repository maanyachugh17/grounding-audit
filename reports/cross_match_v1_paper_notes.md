# Qwen3.5-0.8B length-matched rescue control

[Preregistered protocol](https://github.com/maanyachugh17/grounding-audit/blob/d9b0ed6a9203b7d3d82e15517d6a33ae1ae6eddf/cross_match_v1_prereg.md)

## Suggested results paragraph

On 429 prompts eligible for shortening, transferring baseline stopping decisions improved edited accuracy from 63.87% (274/429) to 67.60% (290/429), with 16 gains and no losses under fresh blinded ratings. Rescue exceeded expected accuracy under uniformly allocated feasible cuts by 6.26 percentage points. The control exactly preserved the distribution of output token counts within each evidence condition (overall mean 45.40 tokens). None of 50,000 sampled allocations matched or exceeded rescue accuracy (corrected upper tail 0.000020). When the control also preserved the identities of the 112 shortened prompts, the descriptive advantage was 2.69 points. These comparisons measure performance against random token cuts on a fixed benchmark.

## Registered comparisons

| Quantity | Generic | Same shortened prompts |
|---|---:|---:|
| Expected accuracy | 61.34% | 64.91% |
| Difference from edit, points | −2.53 | +1.04 |
| Rescue advantage, points | +6.26 | +2.69 |
| Expected rescue gains / losses vs control | 36.92 / 10.07 | 13.14 / 1.58 |
| Expected shortened count | 304.00 | 112 |
| Prompts with one feasible length | 37 | 324 |
| Allocation accuracy percentiles (2.5 / 50 / 97.5) | 59.67 / 61.31 / 62.94% | 63.87 / 64.80 / 65.97% |
| At least rescue / draws | 0 / 50,000 | 0 / 50,000 |
| Corrected upper tail | 0.000020 | 0.000020 |

The percentiles describe allocation variability, not uncertainty over new prompts. Only the generic comparison determines the registered decision. Exact expectations were checked separately by grouping identical length budgets.

| Evidence | Edited | Rescue | Generic | Rescue advantage | Same subset | Rescue advantage |
|---|---:|---:|---:|---:|---:|---:|
| Supporting (143) | 100% | 100% | 83.75% | +16.25 pp | 96.35% | +3.65 pp |
| Insufficient (144) | 63.89% | 73.61% | 72.98% | +0.64 pp | 71.87% | +1.74 pp |
| Contradicting (142) | 27.46% | 28.87% | 26.98% | +1.89 pp | 26.17% | +2.70 pp |

Differences use unrounded estimates. Supporting prompts accounted for 23.24 of 26.85 net expected additional correct answers versus generic cuts. By contrast, 14 of the 16 gains over uncut edited outputs came from insufficient evidence. Generic shortening captured much of that particular improvement. The same-subset comparison suggests that cut placement matters, though sentence boundaries and answer completeness could explain the advantage.

## Scope and disclosure

The original cross_v1 results were known before this follow-up. Three forced continuations (two contradicting, one supporting) were excluded by design. Fresh labels and different eligibility explain why these totals should be reported separately from the original 432-prompt study. The original joint EOS replication still failed. Both checkpoints are from the Qwen family and reused the benchmark.

Two AI-assisted reviews agreed on 10,109 of 10,860 blinded rows. The human adjudicator resolved 751 differences in groups with AI assistance, including recommendations from a participating reviewer. The same reviewers had seen earlier answers. Blinding hid the mapping, though fragments could suggest a policy. Report the differing judgments for similar uncertainty wording in Get Out and ruthenium and the changed Casablanca decision across reviews. Keep the locked primary analysis unchanged. A fresh independent human audit would help assess rubric sensitivity.
