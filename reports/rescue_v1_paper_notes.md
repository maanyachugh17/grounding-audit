# Restoring baseline stopping partially recovered grounded correctness

## Suggested results paragraph

We tested whether the unedited model’s stopping decisions could recover correctness lost after a frozen layer-23 weight edit to Qwen2.5-0.5B-Instruct. At every step, both models read the same evolving rescue prefix. The baseline decided whether to stop, and the edited model selected every emitted token. Across 432 prompts, the intervention increased context-grounded correctness from 147/432 (34.03%) to 160/432 (37.04%), a gain of 3.01 percentage points (paired 95% fact-bootstrap CI 1.62 to 4.63, two-sided sign-flip p = 0.00020). The intervention corrected 13 answers and introduced no new errors in this sample. All gains occurred on negated-distractor prompts. The rescue closed 13 of the 44 net correct answers separating the edited model from the concurrent baseline (29.5%). Accuracy remained 7.18 percentage points below baseline (95% CI 4.63 to 9.95 points below).

## Registered comparisons

All differences are in percentage points. Only rescue minus edit is primary. The other comparisons and breakdowns are descriptive.

| Comparison | Change | 95% CI | Sign-flip p | Gains | Losses |
|---|---:|---:|---:|---:|---:|
| Rescue minus edit | +3.01 | +1.62 to +4.63 | 0.00020 | 13 | 0 |
| Edit minus base | −10.19 | −12.96 to −7.41 | 0.000020 | 1 | 45 |
| Rescue minus base | −7.18 | −9.95 to −4.63 | 0.000020 | 1 | 32 |

| Evidence, 144 prompts each | Base correct | Edit correct | Rescue correct | Rescue minus edit | Forced stops |
|---|---:|---:|---:|---:|---:|
| Supporting | 143 | 139 | 139 | 0.00 | 35 |
| Insufficient | 9 | 6 | 6 | 0.00 | 100 |
| Negated distractor | 39 | 2 | 15 | +9.03 | 39 |

Mean generated lengths were 15.44, 40.45 and 18.69 tokens for base, edit and rescue respectively. The numbers reaching the 128-token cap were 0, 14 and 0. Rescue forced 174 stops and no continuations. All rescue token sequences were verified to be prefixes of the corresponding edited outputs. Thirteen of 45 individual losses were recovered and the one prior gain was retained. The registered net recovery denominator is 45 minus 1.

## Interpretation and limits

The earlier EOS assay established lower stopping probability at identical imposed prefixes. Here the baseline stopped 174 actual edited trajectories earlier, and 13 shorter prefixes passed the rubric where their longer counterparts failed. The intervention therefore establishes that stopping decisions contributed to the observed loss for this edit and benchmark. Earlier termination alone did little for most prompts. Even 100 earlier stops on insufficient-evidence prompts yielded no correctness changes. The condition pattern is descriptive and does not establish a difference between condition effects.

The 29.5% figure is a net gap comparison. It does not estimate a formal mediated proportion. Generic shortening could yield similar gains. This design uses a second model at inference and does not identify a specific internal circuit. The study reuses previously analyzed facts, and covers one checkpoint and one edit. A useful next control would compare the policy with equally aggressive shortening that ignores the current answer, on fresh facts.

## Audit trail

The [registered protocol](https://github.com/maanyachugh17/grounding-audit/blob/c4cd34ea578e21ea2d465888d60449917d8930f6/rescue_v1_prereg.md) used 144 facts with three contexts each, 10,000 paired fact bootstrap samples and 50,000 two-sided fact sign flips with plus-one correction, both seeded at zero. Two AI reviewers (Codex and Claude) rated 853 unique blinded prompt-answer pairs and agreed on 850. A human adjudicated three discrepancies before unblinding. The Codex reviewer had prior involvement in the study and prior analyses of these stimuli. The label lock was verified before scoring. A separate calculation reproduced all three contrasts, intervals and p-values.

Locked labels SHA-256 `4d5a4bd3c23d6832300ff203237fd9b366ef4113c6864e859ba2e16c6c4de7b7`.
