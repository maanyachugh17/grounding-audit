# Grounding audit | ICML collaborator brief

**December 29, 2026 · Work in progress · Controls pending**

A sparse weight edit selected by an automated judge reduced passage-grounded correctness on new facts. Giving the unedited model control over when to stop recovered some correct answers on two Qwen checkpoints. The central open question is whether a simpler rule can do just as well. We have generated those controls and have no scored result for them yet.

## The experiment in one example

Suppose a passage rules out a proposed capital but never names the actual one. An answer that rejects the proposed capital can pass. If it then names a different city without support, it fails, even if that city is the real capital. This is a test of using the supplied evidence. A longer response has more opportunities to violate the rule.

The rescue runs both models on the same evolving text. At each step the original model decides whether to stop. When it continues, the edited model supplies the highest-ranked nonterminal token. This costs a second model pass. It lets us test the contribution of stopping behavior without asking the original model to write the answer.

## Main evidence

| Original rescue evaluations | Qwen2.5-0.5B-Instruct | Qwen3.5-0.8B |
|---|---:|---:|
| Unedited accuracy | 191/432 (44.21%) | 297/432 (68.75%) |
| Edited accuracy | 147/432 (34.03%) | 274/432 (63.43%) |
| Rescued accuracy | 160/432 (37.04%) | 289/432 (66.90%) |
| Rescue gain, percentage points | +3.01 [1.62, 4.63] | +3.47 [1.85, 5.09] |
| Answers improved / worsened vs edited | 13 / 0 | 15 / 0 |
| EOS probability change after a scripted rejection | −51.15 points | +1.86 points |

Brackets give paired 95% fact-bootstrap intervals. All 13 gains on the first model involved negated distractors. On the second, 14 involved insufficient evidence and one involved a negated distractor. **The joint cross-model replication failed** because the preregistered end-of-sequence (EOS) suppression effect reversed, even though the rescue benefit replicated.

## Study record

| Study | Finding and interpretation |
|---|---|
| [arc_v2](runs/arc_v2/audit_report.json) | Exploratory search over 1,440 candidates. Froze layer 23, strength 8, 64 columns on the judge criterion. Selection alone did not validate correctness. |
| [confirm_v1](reports/confirm_v1_paper_notes.md) | 104 new facts, 312 prompts. Reviewed correctness fell from 126 to 105 correct, −6.73 points [−10.26, −3.21]. |
| [length_v1](reports/length_v1_paper_notes.md) | 144 new facts, 432 prompts. Harm persisted with 24 tokens (−6.25 points) and 128 tokens (−9.72 points). |
| [eos_v1](reports/eos_v1_paper_notes.md) and [rescue_v1](reports/rescue_v1_paper_notes.md) | Measured stopping on identical prefixes, then tested the online decision transfer on Qwen2.5. |
| [match_v1](reports/match_v1_paper_notes.md) | Rescue beat random cuts by 11.12 points at the same within-condition length distribution. The descriptive gap was 3.54 points when restricted to the same shortened items. |
| [cross_v1](reports/cross_v1_paper_notes.md) | Refit the direction and columns on Qwen3.5 using the frozen recipe without another sweep. See the joint failure above. |
| [cross_match_v1](reports/cross_match_v1_paper_notes.md) | Rescue beat matched cuts by 6.26 points and same-subset cuts by 2.69 points on 429 eligible prompts. Three forced continuations could not be matched. Preserving already correct supported answers accounted for most of the first gap. |
| [Exploratory pairing](reports/eos_exploratory_report.md) | Half of the 28 original gains had no matching scripted EOS probe. This motivated broader prefix coverage. |
| [trajectory_v1](reports/trajectory_v1_paper_notes.md) | Retrospective replay. Natural vs scripted prefix AUROC was 0.660 vs 0.633, difference +0.028 [−0.100, +0.145]. Superiority was inconclusive. Completed length ranked gains at 0.812 descriptively. |
| [controls_v1](controls_v1_prereg.md) | Both models finished generation. Calibration values, mappings and outcomes remain sealed. Adjudication paused. |

The length-control studies obtained their own ratings. Their randomization tails concern feasible allocations on these fixed prompts. Do not pool repeated studies as independent evidence. The 432 prompts share 144 facts and cover supporting, insufficient and negated contexts. Thousands of truncated variants do not add independent facts.

## Where a collaborator can help now

1. **Protect blinding.** Both submitted reviews cover 1,484 unique rows. There are 70 differences, still unresolved. Both reviewers participated earlier. We recorded a [freshness deviation](reports/controls_v1_review_deviation.md) before comparing ratings. Do not share either review or adjudication answers with a new reviewer. If bringing in two new reviewers, agree and record how they will be used before opening results. An adjudicator should see only blinded prompts, answers and the rubric. Anyone doing blind review should defer reading detailed earlier examples.
2. **Audit the decisive comparison.** The [registered protocol](controls_v1_prereg.md) compares rescue with a constant EOS bias and a minimum-length sentence cutoff. Each was calibrated on 84 diagnostic prompts using lengths alone. Four paired tests use Holm correction. A claim of superiority at comparable mean lengths additionally requires all four gaps to be within two tokens. The first-sentence rule is descriptive. No outcome is known.
3. **Challenge generality.** Both checkpoints are small and from one family. The same synthetic templates and a single selected intervention limit external validity. Prioritize independent human validation, an established intervention and fresh facts on another model family before claiming broad transfer.
4. **Review the literature.** Start with the [stopping audit](reports/icml_novelty_audit.md) and [side-effects audit](reports/icml_combined_pivot_audit.md). These are working assessments. Early stopping, proxy failures and editing side effects have precedents. The candidate contribution is the specific decision transfer and controlled comparison. Do not claim priority or universal EOS suppression.

## Repository map and reproducibility

- The original [confirmation protocol](docs/confirm_v1_prereg.md) and subsequent study-specific preregistrations and Python runners are in this branch. The code for the [decoder](rescue_v1.py), [paired replay](trajectory_v1.py) and [active controls](controls_v1.py) is a useful starting point.
- [Reports and aggregate results](reports/) include completed-study statistics and the current deviation note. The active study is frozen at [4c94417](https://github.com/maanyachugh17/grounding-audit/tree/4c9441732228ffb17b3ab27312c739f4b2b06913). This handoff branch is for collaboration. Registered commands enforce the original tagged checkout and may require private sibling runs, model caches and Intel XPU hardware.
- Earlier answers were reviewed by AI systems with human adjudication and AI assistance. This is not independent human validation. The packet excludes raw reviewer files, answer-level adjudications, sealed outputs and local caches. The existing tracked discovery archive remains in repository history. No existing experiment needs to be restarted.
- The original [research log](RESEARCH_PROGRESS.md) preserves early plans and implementation history. This brief supersedes earlier status snapshots.

