# Should the paper refocus on stopping and rescue?

**Recommendation: not yet.** Keep the audit framing and decide once `controls_v1` is unblinded. The revised draft already gives the stopping result its own section, so waiting costs little.

## For refocusing

- It is the most distinctive result. The handoff's literature search found no paper combining this stop-decision transfer with length-matched controls after an edit. That search was bounded, so it does not establish priority.
- The rescue gain appeared on both checkpoints: +3.01 points [1.62, 4.63] on Qwen2.5 and +3.47 [1.85, 5.09] on Qwen3.5 (432 prompts each, same 144 facts), with no answers made worse.
- It beat random cuts of matched length, by 11.12 and 6.26 points.

## Against refocusing now

- **The mechanism did not replicate.** The joint test failed because the stopping-probability effect reversed (−51.15 vs +1.86 points).
- **Shortening alone gets most of the gains.** Where nearly all gains fall, random cuts reach an expected 12.25 correct against 15 for rescue on Qwen2.5, and 72.98% against 73.61% on Qwen3.5. Most of the advantage over random cuts is in not breaking supported answers.
- **A simpler rule might do as well.** The registered comparison, `controls_v1`, is still blinded.
- **The effect is partial.** Rescue closed 13 of 44 net lost answers on Qwen2.5 and 15 of 23 on Qwen3.5.
- **The evidence is narrow.** It covers 144 reused facts, one model family, one edit that never showed a benefit, and AI-based ratings.

## Decide the framing before unblinding

| `controls_v1` outcome | Framing |
|---|---|
| Rescue beats both simple rules on both models | Refocus: when to stop is prompt-specific information that the edit damages |
| A simple rule is not beaten | Keep the audit framing; stopping is one diagnosed failure. This does not show the rules are equivalent |
| Mixed | Keep the audit framing and report each comparison |

## A hypothesis from Parekh and Hsueh (PMLR 359:946–967, 2026)

Their paper shows that representations can look alike overall (CKA 0.954 and 0.952) while the same change moves them in consistent directions in one model and not another (0.059 vs 0.644). The lesson is to measure the two separately.

It cannot be applied directly here. Our edit writes only along one fixed direction, in the last layer of both models, so its direction is shared by construction. For the same reason, its effect on stopping at a fixed prefix follows exactly from the unedited pass. "Push size and readout explain the effect" is therefore true by algebra there and cannot be tested as a hypothesis.

A version that can fail uses a **middle-layer edit**: after later layers process it, does its direction depend on the evidence in the prompt, and does that affect stopping? It is drafted in `shift_v1_prereg_DRAFT.md`, with new facts and two non-Qwen models.

Treat it as follow-up work. It tests an edit this paper does not contain, and the paper is due January 22, 2027. Explaining the known Qwen reversal stays exploratory, because we already know the answer.

`geometry_v1` already tests whether stopping probability adds predictive value beyond edit geometry, but for repetition, not correctness. Coordinate with it before registering anything new.

## Proposed outline if you refocus

1. Introduction: an edit can change when a model stops, not only what it says
2. Related work: early stopping, length control, side effects of editing
3. The frozen edit and its harm on new facts (`confirm_v1`, `length_v1`)
4. Stopping at fixed text (`eos_v1`)
5. Transferring the stop decision (`rescue_v1`, `cross_v1`, with the failed joint test stated up front)
6. Is it only length? (`match_v1`, `cross_match_v1`, `controls_v1`)
7. What the probes do and do not predict (`trajectory_v1`)
8. Limitations and conclusion
9. Appendix: edit selection, random search, the reasoning case study

The title would need to change. New facts, a second model family and independent human ratings matter more than further analysis of the same 144 facts.
