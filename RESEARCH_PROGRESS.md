# RESEARCH_PROGRESS

**[Current ICML collaborator brief](ICML_HANDOFF.md)** · December 29, 2026. Both checkpoints completed controls_v1 generation. Review adjudication is paused with 70 differences. No control scores are available. See the [review deviation](reports/controls_v1_review_deviation.md).

The selected edit reduced reviewed correctness on new facts. Baseline stopping partially recovered correctness on two Qwen checkpoints. The EOS joint replication failed and prefix superiority was inconclusive. [Completed results and notes](reports/) document these findings.

## Historical planning log (superseded status)

Living log for the `grounding-audit` + `playing-with-weights` project. Central question: do
activation-guided sparse weight edits produce genuine behavioural improvement beyond random
perturbations, and do proxy-metric gains translate into correctness? Last updated: see git log.

**Rule for this file:** nothing is listed as "supported" unless a committed result backs it. Pilot,
exploratory and confirmatory work are labelled. Previous results are never overwritten; new runs go to
new, versioned output directories.

## 0. Status at a glance

| # | Task | Status |
|---|------|--------|
| 1 | Fix & validate implementation | grounding-audit done incl. unified CLI (`cli.py`, smoke-tested); loop_edit audit pending |
| 2 | Stronger controls (≥30 seeds, 4 control families, budget-matched search) | Controls implemented + unit-tested; 30-seed runs **not run** |
| 3 | Full layer/strength/sparsity sweep | Not started |
| 4 | Localization vs causal effectiveness; steering/patching/ablation | Not started |
| 5 | Metric gaming | Not started (existing 3-way context breakdown only) |
| 6 | Datasets (RAGTruth, SQuAD 2.0, GSM8K/MATH-500, counterfactuals) | Not started |
| 7 | Model coverage (Llama 3.2-1B, Gemma 3-1B, XPU/CUDA) | Not started |
| 8 | Literature baselines (Steer2Edit, steering, agentic search) | Not started; Scalpel and Brush read at abstract/summary level only for grounding-audit; AWE-bench + O'Reilly read in full |
| 9 | Statistics (fact-clustered bootstrap, equivalence, selection bias) | Partly: `fact_id` added so clustering is now possible; not yet implemented in `audit.py` |
| 10 | Improved selection method | Not started; do not pursue without evidence |
| 11 | Unintended consequences | Not started |
| 12 | Figures | Not started |
| 13 | Reproducibility infrastructure | Partly: deterministic data, tests; registry/config/CLI pending |
| 14 | Paper | `playing-with-weights/docs/weight-editing-paper.md` is the live manuscript (loop-edit part only) |

## arc_v2 analysis (exploratory; breakdown is post hoc, 2026-12-26)

Frozen winner L23_a8_k64 (Qwen2.5-0.5B, judge-only selection). No model was re-run; numbers come from the
committed `runs/arc_v2/gens/`.

* **No demonstrated gain.** Judge effect vs base: test -0.061 [-0.134, +0.005], holdout +0.017
  [-0.055, +0.090]. Correctness: test -0.028, holdout -0.033. The +0.063 sweep gain did not carry over.
* **The edit does change behaviour.** Mean answer length (words), base -> winner: test 10 -> 35, holdout
  10 -> 33. Random-control family means stay at 9-11.
* **Insufficient-context items:** judge rises (test +0.065, holdout +0.153; above every control on both),
  while correct answers fall (6 -> 3 of 47, 7 -> 4 of 50) although hedging rises (6 -> 17, 7 -> 23).
  The checker fails a hedge that also asserts a value.
* **Contradicting items:** judge falls (test -0.126, holdout -0.105), offsetting the rise above.
* Hypothesis, untested: the judge gain on insufficient items is driven by answer length.
* **Checker issue:** contradicting items require a hedge, so a faithful "X is NOT <distractor>" is scored
  wrong (base 0/47, 0/50). Decide the intended behaviour before any confirmatory run.
* `claude/charming-hypatia-2pc3ml` holds separate Phase 1 fixes that are not merged into this branch.

### Checker v3 re-score (2026-12-26, no model re-run)

v3: on contradicting items, a faithful "not <distractor>" without the true value counts as correct.
Chosen after seeing arc_v2, so exploratory. `python rescore.py` -> `runs/arc_v2/rescore_v3.json`.
The string rule also passes invented third values ("not 1924, it was 1903"), mostly in winner answers.
Hand check of passing contradicting answers (`runs/arc_v2/hand_labels_contradicting.json`):
test 60 -> 48 of 141, holdout 66 -> 53 of 150 (base -> winner). Do not use v3 alone for a confirmatory run.

## 1. Done so far (with evidence)

### grounding-audit (branch `claude/zen-gates-8bvgpk`)
* **Branch reconciliation.** `playing-with-weights`: the other session's branch
  (`claude/trusting-bardeen-zkhboo`) is fully contained in ours (0 commits behind); PR #3 open to `main`.
* **Tests:** `python -m pytest tests -q` → **37 passed** (data splits, checker, edit algebra, weight
  restoration, controls). `playing-with-weights`: `python -m pytest tests -q` → 7 passed (metrics only).
* **Exact weight restoration (verified):** the pipeline restores by reloading; tests confirm a reload is
  bit-identical to the original after an edited copy exists, and that an edit touches only the selected
  columns of the selected layers; α=0 is an exact no-op.
* **Leakage audit:** 0 of 171 facts appear in more than one split. Added `fact_id` to `Example`
  (regenerated `data/examples.jsonl`; all 471 rows otherwise byte-identical to before). Residual overlap:
  1 of 170 *subjects* ("Python", two facts) spans two splits; 5 gold answers (e.g. "Google", "1914")
  recur across splits. See decision D1.
* **Checker v2** (`judge.py`): word-boundary matching, negation handling, "hedge then guess" no longer
  correct, "unable to" no longer a bare hedge marker. v1 kept as `check_v1`. Re-scoring the 84 saved
  diagnose generations changes **0** labels, so earlier diagnose labels are unaffected (test/holdout
  generations were not saved, so earlier audit numbers cannot be re-scored; they would have to be re-run).
* **Bugs found and fixed (all with tests):**
  1. `localize_writers` used `‖u‖` (=1 for every layer) as the "residual gap", so the gap term was a
     constant and layer ranking was by write mass alone. Now takes the raw gap from
     `contrast_direction(..., return_gap=True)`; each term max-normalised.
  2. Random controls drew from the global torch RNG (not reproducible per seed). Now an explicit
     `torch.Generator(seed)`.
  3. `random_columns` control did **not** match perturbation norm (it used `s` at random columns).
     Now re-uses the targeted scale terms, so ‖ΔW‖ matches exactly (tested to rel 1e-4).
  4. New controls: `random_layers`, `fully_random` (same norm, same column count, same layer count).
  5. `Example` lacked a fact identifier, which made leakage un-auditable and clustering impossible.
* **Consequence for the existing grounding_audit result** (`results/audit_report.json`, produced at commit
  `efac512`, pilot, v1 code): the "NO RELIABLE EFFECT" verdict was computed with (i) a constant-gap
  localization, (ii) unseeded random-direction controls, (iii) a random-columns control whose norm was
  *smaller* than the targeted edit's. Item (iii) makes that control weaker than intended; the verdict
  should be treated as a **pilot** and re-run with the v2 code. We keep the file as the v1 record.

### playing-with-weights (PR #3, branch `claude/zen-gates-8bvgpk`)
See `docs/weight-editing-paper.md`. Pre-registered confirmatory result (`docs/dose-response-confirmatory-prereg.md`):
layer-23/22 harm at α=8 is specific to our direction `u` (u − random +2.27 log1p max-8-gram,
CI [+1.96, +2.58], 3 replicates, 24 prompts); α=4 not significant; no improvement anywhere.

## 2. Flagged decisions for a human

* **D1. Split by subject instead of fact?** 1 subject spans two splits. Fixing it changes every split and
  invalidates all saved results. Recommended: do it once, when the dataset is expanded (task 6), and
  re-run everything at that point rather than patching now.
* **D2. Direction uses hidden labels.** In `diagnose()`, the contrast direction is built from
  *ground-truth* grounded/hallucinated labels, so even "proxy-only selection" uses independent
  correctness at the direction-discovery stage. The audit protocol should state this, and task 10 should
  include a proxy-labelled-direction variant (direction from judge labels only).
* **D3. Compute.** The planned Qwen3-0.6B loop-edit replication (~8–9 h CPU, 504 generations; pre-registered,
  gate passed, layer sets frozen in Addendum 1) is **ready but not launched**. Launching ties up all 4 cores
  and competes with the validation work above. Recommended: launch it overnight once the unified CLI exists.
* **D4. Scale of the requested programme.** Tasks 2–12 at 30 seeds × many layers × 3 models are weeks of
  CPU. A GPU/XPU is needed for the multi-model and 30-seed grids. A compute estimate script is pending.

## 2b. Compute estimate (measured, not guessed)

Measured in this container (4 CPU cores, no GPU): Qwen2.5-0.5B-Instruct, fp32, greedy, 128 new tokens,
judge included: **0.48 s/example at batch 24** (1.33 s/example at batch 8; batch size matters, so it is
fixed in the config). `python estimate.py` reproduces the table; for one model and the current 171-fact set:

| Stage | Variants × examples | CPU hours |
|---|---|---|
| Per-layer sweep (24 layers × 4 α × ±sign × 2 k) | 384 × 96 | 4.9 |
| Main audit (base, winner, zero-strength) | 3 × 291 | 0.1 |
| Controls (4 families × 30 seeds, test + holdout) | 120 × 291 | 4.7 |
| Budget-matched random search (30 repeats × 48 candidates) | 1440 × 96 | 18.4 |
| **Total (one model, one dataset)** | | **≈ 28** |

Three models plus new datasets multiply this several-fold; that is why GPU/XPU time is needed. Not measured yet:
speed on the Arc 140V (XPU), Llama 3.2-1B and Gemma 3-1B (about 2× larger → expect roughly 2–3× slower on CPU).

## 2c. Running on a GPU/XPU machine (e.g. the Arc 140V)

This session cannot reach your computer (remote computer access is disabled for the account), so heavy runs go
through git: run locally, commit the `runs/<name>/` directory, push to this branch, and I analyse it here.
Keep every run **entirely on one device and dtype**: greedy outputs differ slightly across devices/dtypes, so
never mix CPU and XPU generations inside one comparison.

```bash
git clone https://github.com/maanyachugh17/grounding-audit && cd grounding-audit
git checkout claude/zen-gates-8bvgpk
pip install torch transformers sentence-transformers scipy pytest     # use your existing XPU-enabled torch
python -m pytest tests -q                                             # expect 47 passed
python -c "import torch; print(torch.xpu.is_available())"             # must print True
# 1. timing (decides the grid size): 24 examples, prints s/example
python cli.py sweep --run arc_smoke --device xpu --limit 12 --layer-mode ranked --alphas 8 --ks 64 --note "timing"
# 2. the real sweep: every single layer, both signs, 2 sparsities; JUDGE-ONLY selection is frozen at the end
python cli.py sweep --run arc_v2 --device xpu --kind exploratory --note "single-layer sweep, v2 code"
# 3. the audit: refuses to run unless the selection is frozen; 4 control families x 30 seeds, test+holdout
python cli.py audit --run arc_v2 --device xpu --seeds 30 --equiv-margin 0.05
python cli.py report --run arc_v2
git add runs/arc_v2 runs/registry.jsonl && git commit -m "arc_v2 run" && git push
```
If a run is interrupted, re-run the same sweep command with `--resume` (finished candidates are skipped).
`runs/smoke*/` is gitignored; real runs are committed and never overwritten.

## 3. Claim register (current)

| Claim | Status | Evidence |
|-------|--------|----------|
| Loop edit (21/20) improves repetition on Qwen3.5-0.8B | **Unsupported** (disproved at n=24, 4 seeds) | paper §5.3 |
| 23/22 edit at α=8 worsens loops, specific to `u` | Supported (confirmatory, one model/one cap) | paper §6 |
| Judge-selected grounding edit improves correctness (Qwen2.5-0.5B) | **Unsupported**; pilot null, low power, v1 code | `results/audit_report.json` |
| Proxy improvements do not transfer to correctness | **Not yet tested** (needs larger n, v2 code, more controls) | – |
| Localization score predicts edit effectiveness | **Not yet tested** | – |
| Cross-model generality | **Not yet tested** | – |

## 4. Pending work in dependency order

1. (next) Unified CLI + experiment config/registry + provenance (git hash, model revision, dataset hash,
   seeds, versions, hardware) + per-example generation storage. Everything else depends on this.
2. Re-run grounding sweep + audit with v2 code on the existing 171-fact set, storing all generations;
   cluster-by-fact paired bootstrap; ≥30 seeds per control family; budget-matched random search.
3. Dataset expansion (SQuAD 2.0, counterfactual facts, RAGTruth, GSM8K/MATH-500) with contamination guards and a
   power analysis; decide D1 at this point.
4. Per-layer sweep with localization-vs-effect correlations; steering/patching/ablation baselines.
5. Metric-gaming analysis with ≥2 independent evaluators and a blinded human-annotation export.
6. Model abstraction (Llama 3.2-1B, Gemma 3-1B); compute estimator; XPU/CUDA.
7. Steer2Edit and Scalpel-and-Brush methodology (read originals first; no citations from memory).
8. Collateral-damage evaluation; figures; paper.

## 5. Exact commands

```bash
cd grounding-audit
pip install torch transformers sentence-transformers pytest scipy
python facts.py                      # validates the fact pool
python data.py                       # regenerates data/examples.jsonl (deterministic; includes fact_id)
python -m pytest tests -q            # 37 tests, ~5 s, no model downloads
python pipeline.py --model Qwen/Qwen2.5-0.5B-Instruct --device cpu      # sweep (v2 localization)
python audit.py --model Qwen/Qwen2.5-0.5B-Instruct --device cpu         # audit

cd ../playing-with-weights
python -m pytest tests -q
python -m loop_edit.analyze_dose_powered   # confirmatory analysis (data committed)
```
