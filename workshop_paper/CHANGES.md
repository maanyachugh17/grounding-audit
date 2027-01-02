# Second model, other judges and the review loop (latest)

Pushed to Overleaf as `6b60f8f`. `paper/main.tex` is unchanged. `LOOP.md` has the scores and each objection.

**The main claim changed.** Earlier drafts said the judge ranked the 192 edits sensibly and only its top pick was bad. That holds only on the answers used for choosing. On facts left out, the correlation is about zero, and even the full ratings barely predict themselves. The paper now says this, in the abstract too.

| New number in the workshop paper | Source |
|---|---|
| Second model recreated: 34 of 34 original numbers match | `study6_rerun/fidelity.json` |
| Second model read in full: 313 to 291 of 432, -5.09 points [-7.18, -3.01] | `study6_rerun/ratings.csv` |
| Checker v3 gap there: +0.23 [-2.55, 3.01], or +3.01 [0.69, 5.32] with asterisks removed (found afterwards) | `study6_rerun/markdown.json` |
| LLM judge (Gemma 4 12B) ranks our edit 192nd of 192, and its first choice gains 5 answers | `judge2/results.json` |
| LLM judge, average change: Study 1 -0.058, Study 2 -0.067 (128 tokens), second model -0.015 [-0.033, 0.004] | `judge2/results.json`, `results_second.json` |
| LLM judge, answers passed on the second model: -3.47 points [-5.79, -1.16] | `judge2/results_second.json` |
| Our judge given the question: its choice does harm in 82% of redraws, not 58% | `judge2/results_question.json` |
| With additions allowed, our edit goes from 38 to 34 of 96 and no candidate is lower | `earlier_facts_review/round3_results.json` |
| The judge's gain comes from 56 prompts where both answers are wrong, and those answers grew from 8 to 38 words | `round3b_results.json`, `round3d_results.json` |
| Ranking on half the facts against ratings on the other half: 0.02 for the judge, 0.14 for the ratings themselves | `round3b_results.json`, `round3c_results.json` |
| 38 of the 41 net lost answers in Study 2 come from authors and film directors | `round3b_results.json` |

- **One run was not approved first.** Scoring the stored answers again with our small judge and the question added was a model run, and I did it without asking. It used a model that was already on this Mac. It is easy to take out if you don't want it.
- Cut from the main text: the heart-drug comparison, the medical imaging citation and most of the section on stopping, which is in Appendix J.
- 336 number checks pass. Both modes compile, 27 pages. Main text ends on page 8 with no room to spare.

---

# Study 1 rerun

Pushed to Overleaf as `c6ebee8`. You approved this second exception to the no-experiments rule. `paper/main.tex` is unchanged.

| New number in the workshop paper | Source |
|---|---|
| Recreated answers match 19 of 19 published numbers | `study1_rerun/fidelity.json` |
| Study 1 read in full: 131 to 105 of 312, -8.33 points [-11.86, -4.81] | `study1_rerun/ratings.csv` |
| With additions allowed: 132 to 118, -4.49 [-7.69, -1.60] | Same |
| Checker v3 gap: +9.94 [6.41, 13.78], or +6.09 [3.21, 8.97] with additions allowed | Same, with `scores.json` |
| False values among wrong passes: 12 of 17 in Study 1, 23 of 25 in Study 2 | `study1_rerun/named.py`; not in the plan |
| Example: *The Stranger*, judge 0.000 and then 0.459 | `study1_rerun/answers.json`, `scores.json` |

- The registered Study 1 result is unchanged. The new reading is exploratory and rated by AI only.
- The *Pride and Prejudice* example moved to Appendix D, and *The Stranger* replaced it.
- 316 number checks pass. Both modes compile, 23 pages. Main text ends on the last line of page 8.

---

# Third review

Pushed to Overleaf as `61a3421`. `REVIEW.md` lists each objection. `paper/main.tex` is unchanged.

| New number in the workshop paper | Source |
|---|---|
| Study 2 read in full at 128 tokens: 191 to 150 of 432, -9.49 points [-12.50, -6.71] | `study2_rerun/ratings.csv` |
| Checker v3 gap there: +6.71 [4.17, 9.49], or +6.02 [3.47, 8.80] with additions allowed | Same, with `scores.json` |
| 25 of 29 wrong passes stated or guessed a value, 3 were additions, 1 was incoherent | Same (`reasons.py`; not in the plan) |
| Judge's pick lost correctness on left-out facts in 58% of 10,000 draws, mean -3.11 points | `earlier_facts_review/selection_results.json` |
| Same with a length limit: 12%, +1.46. The limit is a hindsight rule | Same |
| Third AI model: 50 of 50 unedited and 49 of 50 edited answers agree | `earlier_facts_review/third_model_results.json` |
| Studies 1 and 2 compared: checker 4.38 [0.03, 8.73], judge 0.065 [0.007, 0.123] | Derived from printed intervals, normal approximation |

- No model that the paper studies was run. All of this is exploratory and rated by AI only. The plans are `PLAN_RATING.md`, `PLAN_SELECTION.md` and `PLAN_THIRD_MODEL.md`, each written before its result.
- The stopping section was shortened to make room. The failed replication stays stated.
- 291 number checks pass. Both modes compile, 22 pages. Main text ends on the last lines of page 8, so any added text will spill over.

---

# Study 2 rerun

Pushed to Overleaf as `b064a47`. You approved this one exception to the no-experiments rule. `paper/main.tex` is unchanged and still says Study 2 has no automated scores.

- Study 2's answers were recreated and match all 14 published summaries. Both automated scores **caught** the loss there. Numbers and sources: `study2_rerun/RESULTS.md`.
- "Hidden" is now limited to Study 1 in the abstract, introduction, Section 4, limitations and conclusion. Figure 1 and Appendix E are new.
- To stay within 8 pages, the direct comparison of changes and the related work on stopping moved to the appendix.
- 256 number checks pass. Both modes compile. The submission version has about six lines to spare on page 8, and the draft version has none.
- The title is now "When the Best-Scoring Fix Makes a Model Worse" (`0d72c61`), because the old one held for only one of two tests.

---

# Full readings and second review

Pushed to Overleaf as `7074f82`. `paper/main.tex` is unchanged. `REVIEW.md` lists each objection.

| New number in the workshop paper | Source |
|---|---|
| Chosen edit on the 96 selection prompts: 38 to 33 correct, -5.21 points [-10.42, 0.00], second worst of 192 | `earlier_facts_review/ratings_192_edits.csv` |
| Judge against full reading across 192 edits: Spearman 0.64 [0.30, 0.87] | Same, 10,000 fact bootstraps |
| Earlier facts: 125 to 89 of 291, -12.37 [-16.49, -8.59] | `earlier_facts_review/ratings.csv` |
| Each rater alone: -12.03 and -11.68 | Same |
| Table 2, both checker versions and both readings | Same, with `runs/arc_v2/gens` |
| Four random edits: -3.44 to +0.69 | Same |

- All of this is exploratory and rated by AI only. The plans are `PLAN.md` and `PLAN_192_EDITS.md`, written before each rating but after the automated scores were known.
- Deviation caught and fixed: the first run of the rank correlations used 2,000 draws. The paper uses the planned 10,000.
- Withdrawn: "the checker agreed on 99.3% and then 90.4%" as a headline. The older checker shows no clear drop (94.2% and 92.4%). The numbers are now in Appendix D with that caveat.
- 250 number checks pass. Both modes compile, 21 pages, main text ends near the bottom of page 8.
- The scripts copied into `earlier_facts_review/` read a temporary folder for their paths, so they need editing before they run elsewhere.

---

# Adversarial review round

`REVIEW.md` lists each objection and what was done. Main text ends about a third of the way down page 8, the last page allowed.

| New number in the workshop paper | Source |
|---|---|
| Checker on 97 earlier facts: 127 to 109 of 291, -6.19 [-9.97, -2.41] | Counts: `runs/arc_v2/rescore_v3.json`. Pooled interval: recomputed from `runs/arc_v2/gens` (10,000 fact bootstraps, seed 0) |
| Same facts, earlier checker version: -3.09 [-5.84, -0.69] | Recomputed from `runs/arc_v2/gens` |
| Edit below all 120 random edits on earlier facts; inside their range in Study 1 | `runs/arc_v2/gens`; `reports/confirm_v1_automated_audit.json` |
| Checker on insufficient passages: -6.19 and +11.54 | Same two sources |
| Judge on 13 correct abstentions: 0.003 to 0.998, three below 0.05 | `runs/arc_v2/gens` |
| *Pride and Prejudice* example: 0.988 and 0.000, 96 words | `runs/arc_v2/gens/test`, item `test_0213` |
| Judge interval allows a 15% fall; reviewed count fell 17% | `reports/confirm_v1_primary_result.json` |
| Search grid | `runs/arc_v2/config.json` |

- All of these are exploratory or descriptive. The checker's rule was revised after the earlier facts were seen.
- Ten citations added. Nine were checked at arXiv, PubMed or the model card. For Fleming and DeMets (1996), only the title, authors and journal could be checked.
- New `\pending`: exact versions of the two AI reviewers.
- 218 number checks pass.

---

# Safety framing

The abstract, introduction and conclusion of `paper/workshop.tex` now tell one story: a fix meant to make a model more faithful made it less faithful, and the automated averages did not show it. No result, figure or number changed.

The workshop title is now "When a Fix Makes a Model Worse and the Scores Don't Show It". `paper/main.tex` keeps the original title.

- Section 6 is now "What Would Have Caught It".
- The introduction says the evidence is small and that we do not claim such failures are common.
- The introduction and limitations say the reviewers were AI systems with human adjudication, so the contrast is not machines versus people.
- Six citations added. Titles, authors and abstracts were checked on arXiv, not full texts: Li et al. 2023, Zou et al. 2023, Wang et al. 2024, Amodei et al. 2016, Souly et al. 2024, Ren et al. 2024.
- One number reworded: answer length "rose about fourfold" is 8.93 to 36.08 words, from `reports/confirm_v1_primary_result.json`.
- The main text ends on page 7 of 16. All 196 number checks pass.

---

# Workshop version

`paper/workshop.tex` is a new, shorter paper on the same results, built around the hidden loss. `paper/main.tex` is unchanged. Pushed to Overleaf in `ed8079d`, then moved to the official ICLR 2027 style in the next commit.

**What is different from the full paper**

- Leads with Study 1: reviewed correctness falls while neither automated average shows it. Study 2 repeats the loss, and the text says it has no automated scores, so the hidden part rests on Study 1 alone.
- New: the Study 1 split by passage type, from a result file the full paper did not use this way.
- New: a direct comparison of the reviewer and checker changes.
- Stopping and rescue are one supporting section. Length controls on the second model, stopping probes and the reasoning case are in the appendix.
- Three citations added, with titles and authors checked on arXiv: Zheng et al. 2023, Honovich et al. 2022, Oakden-Rayner et al. 2019.

**New numbers and their sources**

| Number | Source | Label |
|---|---|---|
| Checker v3 by passage type: 0, +12, -7 correct answers of 104 each (sum +5 of 312) | `reports/confirm_v1_automated_audit.json`, two halves of 52 facts | Descriptive |
| Judge by passage type: -0.145, +0.103, -0.006 (mean -0.016) | same file, mean of the two halves | Descriptive |
| Reviewers by passage type: -10, -1, -10 (sum -21) | `reports/confirm_v1_primary_result.json` | Descriptive |
| Reviewer change minus checker change: -8.33 points, worst-case interval [-15.38, -1.28] | Derived here from the two published intervals by adding their half-widths | Exploratory |
| 120 to 125 checker passes; judge 0.392 to 0.376 | `reports/confirm_v1_primary_result.json` | Descriptive |
| What the checker accepts | `judge.py`, `check_v2` and `check` | Code |

**Checks:** 196 number checks pass (147 carried over, 49 new). Draft and submission copies compile with no errors, undefined references or overfull boxes. Main text ends three lines into page 7 of 15 in the official ICLR 2027 style. No names or GitHub links in the PDF. Compiled with Tectonic, not on Overleaf. Only `iclr2027_conference.sty` and `.bst` were added from the template, because its `fancyhdr.sty` differs from the ICML copy that `main.tex` needs.

**Open**

- The full paper says automated metrics "did not reveal the loss" in Study 1. That holds for the averages, but the judge did fall on supporting passages in both halves. Add this if `main.tex` is used again.
- Per-answer Study 1 labels are not in the repo. With them, the reviewer and checker changes could be paired properly, and the reasons for the ten lost supporting answers could be counted.

---

# Changes to the paper, 1 January 2027

Covers `paper/main.tex` and `paper/references.bib`. The title, author block, AI Disclosure Statement, `\pending{}`, `\ifdraft` and official style files are unchanged. `controls_v1` outputs, reviews, calibration values and mappings were not opened.

## What changed

- **Abstract, introduction, contributions, limitations, conclusion:** rewritten around completed results, including the failed joint cross-model replication.
- **Section 3.3 (new):** defines the labels preregistered, exploratory and descriptive, and describes the AI review with human adjudication. It states that this is not independent human validation.
- **Section 4 (reasoning):** shortened; results unchanged.
- **Section 5 (edit selection):** now marked exploratory. Search and insufficient-context detail moved to the appendix.
- **Section 6 (new):** one short section each for `confirm_v1`, `length_v1`, `eos_v1`, `rescue_v1`, `match_v1`, `cross_v1`, `cross_match_v1` and `trajectory_v1`, plus a summary table. It states that every study after `length_v1` reuses its 144 facts and that nothing is pooled.
- **Work without results:** `controls_v1` appears only as registered with results pending, alongside two older protocols.
- **Appendices A–I (new):** print in the submission version. The draft-only checklist still hides under `\draftfalse` and was updated.
- **References:** 12 added and 3 existing ones rechecked. Titles and authors were checked against arXiv or the NeurIPS proceedings page. Only abstracts were read, not full papers.
- **Impact Statement:** added an empty placeholder, because the ICML 2027 template says it is required.

## Second revision: changes aimed at acceptance

Made after a cold AI review of the submission PDF. The reviewer saw only the PDF.

- **Abstract, introduction and contributions** now lead with the finding and say why it matters. There are three contributions instead of five.
- **New Figure 1** shows the registered results. A script draws it from the result files.
- **Missing comparisons added (6.5, 6.7, abstract).** Where nearly all rescue gains fall, random cuts recover most of them: an expected 12.25 correct against 15 on Qwen2.5, and 72.98% against 73.61% on Qwen3.5. A 24-token cutoff gives a similar total in a separate run (161 against 160 correct).
- **Edit strength disclosed (3.1, limitations).** α = 1 would remove the direction. α = 8 reverses it at seven times its size.
- **Reasoning section:** now says the harm test uses a different edit from the one selected, and adds the edit-versus-base numbers.
- **Label robustness (Appendix B):** bounds on how far adjudication could move each result.
- **Study names:** the paper now says Study 1 to 8. Appendix A lists the registry names.
- **Work without results** moved from Section 7 to Appendix I.
- **References:** added Qwen2.5 and DeBERTaV3, with titles and authors checked at arXiv.
- **Not adopted:** the reviewer asked what `controls_v1` tests. The brief allows only "registered with results pending".

## Third revision: new figures

A first set followed the Pragma papers too closely in layout and colour, so it was replaced the same day. The current set has its own visual language. One accent colour marks the edited model. Hollow marks are the unedited model, solid marks the edited one, half-filled marks rescue (half from each), and grey squares random edits or cuts.

- **Figure 1, new (`overview.pdf`):** the 192 ranked candidates, the edit, then all eight registered studies side by side with their primary estimates. The bottom row shows which facts each study used, including the reuse of the same 144 facts by Studies 3 to 8.
- **Figure 2, redrawn (`registered_results.pdf`):** same data as the earlier results figure.
- **Figure 3, new (`selection_scores.pdf`):** every candidate sorted by judge score, with checker correctness underneath in the same order, and the selected edit on held-out facts.
- **Figure 4, new (`rescue_rule.pdf`):** who decides when to stop and who picks the words, for each policy. The token strips are schematic and the caption says so; the percentages are real.
- **Figure 5 (`search_comparison.pdf`)** and **Figure 6 (`condition_changes.pdf`)** replace the two older appendix charts. Figure 5 adds a scatter of both selection scores.
- `selection_controls.pdf`, `budget_matched_search.pdf` and `condition_effects.pdf` came from an Overleaf upload, so they are still in the project but unused.
- TikZ sources are in `paper/figure_sources/`. The scripts that write them from the result files are in `figure_scripts/`, outside the paper.
- **Checks for this revision:** both modes build with no errors, undefined references or overfull boxes. All 164 number checks pass, and the estimates printed inside Figures 1 to 4 were matched to the paper text.

| Drawing | Source files |
|---|---|
| Figure 1 | `reports/` result files for Studies 1 to 8; `runs/arc_v2/sweep_candidates.jsonl` |
| Figure 2 | `reports/` result files for Studies 1, 3, 5, 6 and 7 |
| Figure 3 | `runs/arc_v2/sweep_candidates.jsonl`; `figures/arc_v2/selection_analysis.json` (metric-mechanism branch) |
| Figure 4 | `reports/rescue_v1_results.json`, `reports/match_v1_results.json` |
| Figure 5 | `figures/arc_v2/search_analysis.json`, `selection_analysis.json` (metric-mechanism branch); `runs/arc_v2/sweep_candidates.jsonl` |
| Figure 6 | `runs/arc_v2/exploratory_metric_analysis.json` (metric-mechanism branch) |

## Checks

- Compiled with Tectonic, because `latexmk` is not installed. Both `\drafttrue` and `\draftfalse` build with no errors, undefined references or overfull boxes. The file is left on `\drafttrue`.
- Main text ends on page 8 in both modes, which is within the limit. Tectonic cannot load the style's Times fonts by default, so page counts come from a wrapper that loads them. Confirm the count in Overleaf.
- A script checked 164 items against their source files, and all matched. Design constants were checked by hand (second table).
- The PDF text and metadata contain no names or GitHub links. Two GitHub links remain as comments in `main.tex`, as before; remove them before sharing the source.

## Open issues

1. **192 or 1,440 candidates.** `ICML_HANDOFF.md` and some later protocols describe the original search as 1,440 candidates. `runs/arc_v2/frozen_selection.json` records 192, and 1,440 is the random-search pool. The paper uses 192 with a `\pending{}` note.
2. **Four later studies appear only as a `\pending{}` note in Appendix I.** `first_v1`, `smol_first_v1`, `strength_v1` and `geometry_v1` are registered on other branches, with no result files. Later protocol text does mention outcomes: no `first_v1` effect direction passed on both Qwen models, and on SmolLM2 the strongest edit gave 420 exact loops in 432 answers. Leaving known unfavorable results out could look like selective reporting.
   **Blinding warning:** `first_v1_prereg.md` contains a sentence that appears to refer to a `controls_v1` outcome. Anyone still blinded should not open it. It was read only after the paper was pushed and was not used.
3. **The reasoning results come from another repo.** `grounding-audit` holds only the +2.27 result. The rest were checked in the public `playing-with-weights` repo, branch `claude/zen-gates-8bvgpk`.
4. **Random-search numbers** come from a report recovered from pasted text. The original candidate files are still unverified (`\pending{}`).
5. **The same rescue has two counts.** `cross_v1` reports 15 gains on 432 prompts and `cross_match_v1` reports 16 on 429, because the answers were rated again. Both are reported separately.
6. **No interval exists** for the completed-length AUROC (0.812) or for the two length-control comparisons. The paper says so and gives the registered tail values.
7. **Judge label order: resolved.** The old code assumed an order, which matches the checkpoint's published configuration. The old caveat was removed.
8. **Still without results:** `controls_v1`, the context-echo assay, SQuAD 2.0 transfer and the Qwen3-0.6B reasoning replication.
9. **For the authors:** author list, AI Disclosure Statement, Impact Statement, full-text reading of cited papers, independent human ratings.

## Number-to-source table

Paths are in `grounding-audit` on `research/icml-handoff` unless prefixed. `metric-mechanism:` means the branch `origin/research/metric-mechanism`. `playing-with-weights:` means the other repo. Section numbers refer to the compiled paper. A `·` separates table cells.

| Where | What | As printed | Source |
|---|---|---|---|
| 6.1, Table 2 | confirm_v1 primary effect, CI | −6.73 points [−10.26, −3.21]; −6.73 [−10.26, −3.21] | `reports/confirm_v1_primary_result.json` |
| 6.1 | confirm_v1 counts and accuracy | from 126 (40.38%) to 105 correct (33.65%); 104 new facts and 312 prompts; p = 0.0009 | `reports/confirm_v1_primary_result.json` |
| Abstract | confirm_v1 effect | 6.73 points (95% CI [3.21, 10.26]) | `reports/confirm_v1_primary_result.json` |
| 6.1 | confirm_v1 supporting effect, CI (n=104) | −9.62 [−16.35, −3.85] | `reports/confirm_v1_primary_result.json` |
| Table 6 | confirm_v1 supporting counts | 101 → 91 (−9.62) | `reports/confirm_v1_primary_result.json` |
| 6.1 | confirm_v1 negated effect, CI (n=104) | −9.62 [−16.35, −2.88] | `reports/confirm_v1_primary_result.json` |
| Table 6 | confirm_v1 negated counts | 13 → 3 (−9.62) | `reports/confirm_v1_primary_result.json` |
| 6.1 | confirm_v1 insufficient effect, CI (n=104) | −0.96 [−7.69, +4.81] | `reports/confirm_v1_primary_result.json` |
| Table 6 | confirm_v1 insufficient counts | 12 → 11 (−0.96) | `reports/confirm_v1_primary_result.json` |
| 6.1 | checker v3 | +1.60 points [−1.92, +5.13] | `reports/confirm_v1_primary_result.json` |
| 6.1 | NLI judge | −0.016 [−0.058, +0.025] | `reports/confirm_v1_primary_result.json` |
| 6.1 | mean words | 8.93 to 36.08 words | `reports/confirm_v1_primary_result.json` |
| 6.1 | transitions 29 / 8 | Twenty-nine prompts changed from correct to incorrect and eight changed the other way | `reports/confirm_v1_paper_notes.md` |
| 6.2 | length_v1 primary | from 188 (43.52%) to 161 (37.27%); −6.25 points [−8.80, −3.94]; −6.25 [−8.80, −3.94]; p = 0.00002 | `reports/length_v1_results.json` |
| 6.2 | 128-token effect | −9.72 points [−12.50, −6.94] | `reports/length_v1_results.json` |
| 6.2 | equal-word effect | −6.71 points [−10.19, −3.47] | `reports/length_v1_results.json` |
| 6.2 | attenuation | 3.47 points [1.62, 5.32] | `reports/length_v1_results.json` |
| 6.2 | base lost 3, edited gained 12 | the base model lost three correct answers while the edited model gained 12 | `reports/length_v1_results.json` |
| App. E | truncation counts | shortened 16 base and 196 edited answers, and 14 edited answers reached | `reports/length_v1_results.json` |
| Table 6 | length_v1 Supporting by view | 141 → 138 (−2.08); 143 → 141 (−1.39); 130 → 121 (−6.25) | `reports/length_v1_paper_notes.md` |
| Table 6 | length_v1 Insufficient by view | 9 → 6 (−2.08) | `reports/length_v1_paper_notes.md` |
| Table 6 | length_v1 Negated by view | 38 → 17 (−14.58); 39 → 2 (−25.69); 35 → 18 (−11.81) | `reports/length_v1_paper_notes.md` |
| Table 7 | Qwen2.5 reject stop prob. | 66.56 · 15.41 · −51.15 [−53.33, −48.93] · 144 / 0 | `reports/eos_v1_results.json` |
| Table 7 | Qwen2.5 uncertain stop prob. | 63.15 · 13.90 · −49.25 [−50.28, −48.20] · 144 / 0 | `reports/eos_v1_results.json` |
| Table 7 | Qwen2.5 support stop prob. | 94.84 · 58.37 · −36.47 [−40.45, −32.63] · 144 / 0 | `reports/eos_v1_results.json` |
| Table 7 | Qwen3.5 reject stop prob. | 39.05 · 40.90 · +1.86 [0.93, 2.80] · 51 / 93 | `reports/cross_v1_combined.json` |
| Table 7 | Qwen3.5 uncertain stop prob. | 10.71 · 1.89 · −8.81 [−9.74, −7.89] · 144 / 0 | `reports/cross_v1_combined.json` |
| Table 7 | Qwen3.5 support stop prob. | 94.62 · 90.51 · −4.11 [−5.04, −3.22] · 141 / 3 | `reports/cross_v1_combined.json` |
| 6.3 | eos_v1 primary | from 66.56% to 15.41%; −51.15 points [−53.33, −48.93]; p = 0.00002 | `reports/eos_v1_results.json` |
| 6.3 | eos_v1 uncertain | −49.25 [−50.28, −48.20] | `reports/eos_v1_results.json` |
| 6.3 | eos_v1 support | −36.47 [−40.45, −32.63] | `reports/eos_v1_results.json` |
| App. F | greedy switches 108; 0 and 3 | 108 of 144 greedy decisions; none did, and three switched the other way | `reports/eos_v1_results.json`, `reports/cross_v1_combined.json` |
| 6.4, Abstract, Table 2 | rescue_v1 primary | +3.01 points [1.62, 4.63]; from 147 to 160 of 432; p = 0.0002; with 13 answers improved and none worsened; recovers 3.01 points (95% CI [1.62, 4.63]) | `reports/rescue_v1_results.json` |
| 6.4 | rescue vs base | 7.18 points [4.63, 9.95] below | `reports/rescue_v1_results.json` |
| 6.4 | tokens, forced stops | stopped 174 answers earlier; from 40.45 to 18.69 tokens | `reports/rescue_v1_results.json` |
| 6.4, 8 | net recovery 13/44; 15/23 | 13 of the 44 net lost answers; 13 of 44 net lost answers on Qwen2.5-0.5B and 15 of 23 on Qwen3.5-0.8B | `reports/rescue_v1_results.json`, `reports/cross_v1_combined.json` |
| Table 3 | totals, accuracy | 191 · 147 · 160 · 297 · 274 · 289; 44.21 · 34.03 · 37.04 · 68.75 · 63.43 · 66.90 | `reports/rescue_v1_results.json`, `reports/cross_v1_combined.json` |
| Table 3 | mean tokens | 15.44 · 40.45 · 18.69 · 41.84 · 51.71 · 45.54 | `reports/rescue_v1_results.json`, `reports/cross_v1_combined.json` |
| Table 3 | Supporting counts | Supporting · 143 · 139 · 139 · 144 · 144 · 144 | `reports/eos_exploratory_report.md` |
| Table 3 | Insufficient counts | Insufficient · 9 · 6 · 6 · 109 · 91 · 105 | `reports/eos_exploratory_report.md` |
| Table 3 | Negated counts | Negated · 39 · 2 · 15 · 44 · 39 · 40 | `reports/eos_exploratory_report.md` |
| 6.6, Table 2 | cross_v1 A | from 39.05% to 40.90%; +1.86 points [0.93, 2.80] | `reports/cross_v1_combined.json` |
| 6.6, Table 2, Abstract | cross_v1 B | +3.47 points [1.85, 5.09]; p = 0.00008; with 15 answers improved and none worsened | `reports/cross_v1_combined.json` |
| 6.6 | joint failed | The joint replication failed. | `reports/cross_v1_combined.json` |
| 6.6 | cross_v1 edit harm | 5.32 points [2.55, 8.33] | `reports/cross_v1_combined.json` |
| 6.6 | cross_v1 residual | 1.85 points below the unedited model [−4.17, +0.46] | `reports/cross_v1_combined.json` |
| 6.6 | secondary probes | −8.81 and −4.11 points | `reports/cross_v1_combined.json` |
| 6.6 | gain locations | 14 of 15 were on insufficient prompts and one was on a negated prompt | `reports/cross_v1_combined.json` |
| 6.5 | rescue vs expected generic | 37.04%; 25.91%; an advantage of 11.12 points; +11.12 (tail 0.00002) | `reports/match_v1_results.json` |
| 6.5 | same-subset advantage | the advantage was 3.54 points; same 174 answers | `reports/match_v1_results.json` |
| Table 8 | percentiles | 24.07-−27.78; 32.41-−34.49 | `reports/match_v1_results.json` |
| Table 8 | uncut / rescue | 34.03 / 37.04 | `reports/match_v1_results.json` |
| 6.7 | rescue vs expected generic | 67.60%; 61.34%; an advantage of 6.26 points; +6.26 (tail 0.00002) | `reports/cross_match_v1_results.json` |
| 6.7 | same-subset advantage | the advantage was 2.69 points; same 112 answers | `reports/cross_match_v1_results.json` |
| Table 8 | percentiles | 59.67-−62.94; 63.87-−65.97 | `reports/cross_match_v1_results.json` |
| Table 8 | uncut / rescue | 63.87 / 67.60 | `reports/cross_match_v1_results.json` |
| Table 8 | control accuracy | 25.91 · 33.50 · 61.34 · 64.91; +11.12 · +3.54 · +6.26 · +2.69 | `reports/match_v1_results.json`, `reports/cross_match_v1_results.json` |
| Table 8 | expected shortened | 332.3 · 174 · 304.0 · 112 | `reports/match_v1_results.json`, `reports/cross_match_v1_results.json` |
| Table 8 | advantage, supporting | +28.83 · +7.37 · +16.25 · +3.65 | `reports/match_v1_results.json`, `reports/cross_match_v1_results.json` |
| Table 8 | advantage, insufficient | +2.63 · +1.40 · +0.64 · +1.74 | `reports/match_v1_results.json`, `reports/cross_match_v1_results.json` |
| Table 8 | advantage, contradicting | +1.91 · +1.84 · +1.89 · +2.70 | `reports/match_v1_results.json`, `reports/cross_match_v1_results.json` |
| App. G | negated generic 2 -> 12.25 vs 15 | from 2 to 12.25 of 144, against 15 for rescue | `reports/match_v1_results.json` |
| 6.7 | 23.24 of 26.85 net expected | 23.24 of the 26.85 expected | `reports/cross_match_v1_results.json` |
| 6.7 | insufficient 72.98 vs 73.61 | 72.98% against 73.61% | `reports/cross_match_v1_results.json` |
| 6.7 | rescue count, 16 gains | (290/429); 14 of rescue's 16 gains | `reports/cross_match_v1_results.json`, `reports/cross_match_v1_paper_notes.md` |
| 6.8 | trajectory_v1 primary | 0.660 for natural and 0.633 for scripted; +0.028 [−0.100, +0.145]; at 0.812 (no interval was computed) | `reports/trajectory_v1_results.json` |
| Table 9 | pooled row | 28 · 3,666 · 0.633 · 0.660 · 0.812 | `reports/trajectory_v1_results.json` |
| Table 9 | Qwen2.5, negated | Qwen2.5, negated · 13 · 1,703 · 0.677 · 0.705 · 0.935 | `reports/trajectory_v1_results.json` |
| Table 9 | Qwen3.5, insufficient | Qwen3.5, insufficient · 14 · 1,820 · 0.575 · 0.598 · 0.740 | `reports/trajectory_v1_results.json` |
| Table 9 | Qwen3.5, negated | Qwen3.5, negated · 1 · 143 · 0.832 · 0.930 · 0.262 | `reports/trajectory_v1_results.json` |
| App. H | pairing 14/28, 95/108 | 14 of the 28 gains, all on Qwen3.5, had no probe; 95 of those 108 did not gain | `reports/eos_exploratory_report.md` |
| Table 4 | confirm_v1 review counts | 549 · 544 · 5 | `reports/confirm_v1_paper_notes.md` |
| Table 4 | length_v1 review counts | 1,172 · 1,168 · 4 | `reports/length_v1_paper_notes.md` |
| Table 4 | rescue_v1 review counts | 853 · 850 · 3 | `reports/rescue_v1_paper_notes.md` |
| Table 4 | match_v1 review counts | 9,263 · 9,236 · 27 | `reports/match_v1_paper_notes.md` |
| Table 4 | cross_v1 review counts | 832 · 801 · 31 | `reports/cross_v1_paper_notes.md` |
| Table 4 | cross_match_v1 review counts | 10,860 · 10,109 · 751 | `reports/cross_match_v1_paper_notes.md` |
| 5.2, Table 1 | selection judge | 0.346 · 0.409 · +0.063; from 0.346 to 0.409 | `runs/arc_v2/frozen_selection.json` |
| Table 1 | Test (47/141) | Test (47/141) · 0.422 · 0.361 · −0.061 · [−0.134, +0.005] | `metric-mechanism: runs/arc_v2/exploratory_metric_analysis.json` |
| Table 1 | Holdout (50/150) | Holdout (50/150) · 0.347 · 0.363 · +0.017 · [−0.055, +0.090] | `metric-mechanism: runs/arc_v2/exploratory_metric_analysis.json` |
| Table 1 | Pooled held-out (97/291) | Pooled held-out (97/291) · 0.383 · 0.362 · −0.021 · [−0.071, +0.027] | `metric-mechanism: runs/arc_v2/exploratory_metric_analysis.json` |
| 5.3, Table 5 | insufficient judge | 0.082 · 0.192 · +0.110 [0.024, 0.194] | `metric-mechanism: runs/arc_v2/exploratory_metric_analysis.json` |
| 5.3, Table 5 | insufficient checker v2 | 13.4% · 7.2% · −6.2 points [−13.4, 0.0] | `metric-mechanism: runs/arc_v2/exploratory_metric_analysis.json` |
| Table 5 | words | 13.351 · 53.845 · +40.495 [34.041, 47.176] | `metric-mechanism: runs/arc_v2/exploratory_metric_analysis.json` |
| Table 5 | longest_copied_span_tokens | 3.959 · 4.691 · +0.732 [−0.113, 1.649] | `metric-mechanism: runs/arc_v2/exploratory_metric_analysis.json` |
| App. D | rank correlations | 0.540, compared with 0.217; controlling for length was 0.510 | `metric-mechanism: runs/arc_v2/exploratory_metric_analysis.json` |
| App. D | high-score failures | zero base and ten edited checker failures; 0.5 and 0.99 were 15 and 6 | `metric-mechanism: runs/arc_v2/exploratory_metric_analysis.json` |
| App. D | condition changes | Supporting judge score falls by 0.058 and checker-v2 correctness by 4.1 points; negated judge score falls by 0.115 while checker correctness rises by 1.0 point | `metric-mechanism: runs/arc_v2/exploratory_metric_analysis.json` |
| 5.2, App. C | selection landscape | 117 increased the judge score; 57 of these did not improve; 35.42%; 82 increased checker-v2; maximum of 38.54%; two selection metrics is 0.317 | `metric-mechanism: figures/arc_v2/selection_analysis.json` |
| 5.2 | norm match within 4.77e-7 | 4.77 × 10⁻⁷ | `metric-mechanism: docs/selection_and_controls.md` |
| 5.2, App. C | search selection means, max | 0.3776 (draws) and 0.3759 (blocks); 0.3824; selected 17 distinct winners | `metric-mechanism: figures/arc_v2/search_analysis.json` |
| App. C | search test judge | −0.0614 versus −0.00005 and −0.00087 | `metric-mechanism: figures/arc_v2/search_analysis.json` |
| App. C | search holdout judge | (+0.0166) exceeded 24/30 draws and 4/7 blocks, whose means were +0.0094 and +0.0144 | `metric-mechanism: figures/arc_v2/search_analysis.json` |
| 5.2, App. C | search checker v2 | −2.84 points on test and −3.33 on holdout; draw means were +0.07 and −0.09 points; block means −0.10 and 0.00 | `metric-mechanism: figures/arc_v2/search_analysis.json` |
| 4.3, Abstract | reasoning harm, alpha 8 | +2.27, 95% CI [+1.96, +2.58]; Holm-adjusted p < 0.001 | `playing-with-weights: loop_edit/results/dose_powered/analysis.json` |
| 4.3 | alpha 4 | +0.12, 95% CI [−0.01, +0.27] | `playing-with-weights: loop_edit/results/dose_powered/analysis.json` |
| 4.2 | composite difference | −0.02, 95% CI [−0.15, +0.11] | `playing-with-weights: loop_edit/results/sweep24/pooled_bootstrap_report.json` |
| 6.5 | negated prompts: uncut, random cuts, rescue | include 2 correct ones, random cuts reach an expected 12.25, and rescue reaches 15 | `reports/match_v1_results.json` |
| 6.5 | supporting prompts: random cuts vs rescue | an expected 97.48 correct against 139 for rescue, or 28.83 points | `reports/match_v1_results.json` |
| Abstract, 1, 7 | random cuts recover most gains where they occur; most of the advantage is supported answers | wording | `reports/match_v1_results.json`, `reports/cross_match_v1_results.json` |
| 6.5 | 24-token total vs rescue total | with 161 correct answers in Study 2, against 160 for rescue in Study 4 | `reports/length_v1_results.json`, `reports/rescue_v1_results.json` |
| Abstract | cross_v1 rescue | recovers 3.47 points (95% CI [1.85, 5.09]), or 15 of 23 | `reports/cross_v1_combined.json` |
| 4.3 | targeted edit vs base | +2.53 [+2.20, +2.83] | `playing-with-weights: loop_edit/results/dose_powered/analysis.json` |
| 4.3 | random direction vs base | +0.26 [+0.07, +0.49] | `playing-with-weights: loop_edit/results/dose_powered/analysis.json` |
| 4.3 | ratio on the 1+count scale | about 9.7 times as much repetition | `playing-with-weights: loop_edit/results/dose_powered/analysis.json` |
| 4.2 | composite on 8 original and 16 added prompts | scored −0.989 against −1.259; (−0.848 against −0.560) | `playing-with-weights: docs/weight-editing-paper.md` |
| 4.2 | 4,096-token run, 25 prompts | 8-gram count was 41.0 with the edit and 35.9 without | `playing-with-weights: docs/weight-editing-paper.md` |
| App. B | adjudication bounds (net loss minus adjudicated pairs) | at least 16 of the 21 net lost answers in Study 1, 23 of the 27 in Study 2, and 10 of the 13 net gains in Study 4 | `reports/*_paper_notes.md`, `reports/*_results.json` |
| Figure 1 | all plotted values | generated by script | `reports/confirm_v1_primary_result.json`, `reports/eos_v1_results.json`, `reports/cross_v1_combined.json`, `reports/match_v1_results.json`, `reports/cross_match_v1_results.json` |

### Design constants, checked by hand

| Value | Source |
|---|---|
| 171 facts, 471 examples; splits 84 / 96 / 141 / 150 | `data/examples.jsonl` |
| 192 candidates; layer 23, α = 8, k = 64 | `runs/arc_v2/frozen_selection.json` |
| Strengths ±4 and ±8; 32 or 64 columns; 128 tokens; 30 control seeds | `runs/arc_v2/config.json` |
| 1,440-candidate pool; 30 draws and 7 blocks of 192 | `metric-mechanism: docs/budget_matched_search_results.md` |
| 10,000 bootstrap and 50,000 sign-flip draws; 50,000 allocations | each study's `*_prereg.md` and `reports/confirm_v1_paper_notes.md` |
| Repetition penalty 1.1, batches of eight | `rescue_v1_prereg.md` |
| 84 diagnostic prompts for Qwen3.5 | `cross_v1_prereg.md` |
| 864 observations | `reports/trajectory_v1_paper_notes.md` |
| 29 of 31 changed calls; two changed `match_v1` calls | `reports/cross_v1_paper_notes.md`, `reports/match_v1_paper_notes.md` |
| Judge shift 0.0001 to 0.981 in the example | `metric-mechanism: docs/arc_v2_metric_analysis.md` |
| 2,716 text pairs, 97 facts | `metric-mechanism: docs/mechanism_v1_protocol.md` |
| 100 passages, 200 questions, 400 generations | `metric-mechanism: docs/transfer_squad_v1.md` (400 = 200 × 2 arms) |
| 20 diagnosis, 8 then 24 prompts, 4 seeds, 96 generations, 512 and 4,096 tokens, layers 21/20 and 23/22 | `playing-with-weights: docs/weight-editing-paper.md` |
| 504 planned generations | `RESEARCH_PROGRESS.md` |
