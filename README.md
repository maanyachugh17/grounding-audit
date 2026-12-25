# grounding_audit

**Does weight editing for grounding actually reduce hallucination, or does
it just game the judge?** — a Scalpel-and-Brush-style audit applied to the
grounding/hallucination setting, reusing the `loop_edit` edit mechanism
from `playing-with-weights`.

## How this maps to your existing repo

| playing-with-weights (loop_edit) | grounding_audit |
|---|---|
| contrast: early-window vs late-window tokens | contrast: grounded vs hallucinated generations (ground truth from `GroundTruthChecker`, never the judge) |
| metric optimized: composite loop-closure score | metric optimized: NLI grounding judge score |
| selection: best score on held-out practice sweep | selection: best **judge** score on sweep split (deliberately naive) |
| missing piece (per the sanity check) | **the whole point of this module**: random-edit controls + a correctness check hidden from selection + bootstrap CIs, run BEFORE trusting any result |

## Pipeline

```
data.py       -> builds grounded-QA examples with INDEPENDENT ground truth
                 (context_entails_answer), separate from any judge
judge.py      -> GroundingJudge (NLI, what the edit optimizes against)
                 GroundTruthChecker (ground truth, held back from selection)
pipeline.py   -> diagnose -> contrast_direction -> localize_writers ->
                 apply_edit -> sweep (selects by judge score ONLY)
audit.py      -> THE CONTRIBUTION: random controls, hidden correctness
                 check, held-out splits, bootstrap CIs, verdict
```

## What's real vs. what's a stub

- `data.from_synthetic_templates()` builds from `facts.py` (171 validated
  short-value facts) -> 471 examples, split BY FACT (no fact crosses splits):
  diagnose 84 / sweep 96 / test 141 / holdout 150. Seeded and deterministic.
  The diagnose split is deliberately ~50% supporting contexts so the
  grounded/hallucinated buckets are usable (a small model rarely hedges, so
  with the natural 1/3 supporting mix almost everything is "hallucinated").
  Run `python facts.py` to validate the pool after editing it. Still short of
  the power-analysis target for small effects (see below); wire up
  `data.from_beir_subset()` to go further.
- `judge.GroundingJudge` needs `sentence-transformers` and downloads
  `cross-encoder/nli-deberta-v3-base` on first use. The label order is read
  from the checkpoint's own `id2label` (for this checkpoint:
  contradiction, entailment, neutral), and on load a behavioral self-check
  scores three unambiguous NLI pairs and refuses to run if the labels come
  out wrong.
- `judge.GroundTruthChecker` passes an answer only if it does the right
  thing: on answerable items it must affirm the gold value, must not affirm
  the distractor, and must not hedge; on unanswerable items it must hedge
  explicitly and affirm neither value ("not stated, but it's Canberra" is a
  `parametric_leak` and fails). Mentions inside a negated clause ("it is NOT
  Sydney") are not assertions. Values match on word boundaries, ignoring
  case and accents. Every check also returns an `outcome` label
  (`correct_answer`, `correct_abstention`, `parametric_leak`,
  `asserted_distractor`, `wrong_abstention`, `uncommitted`, `empty`, ...).
  `tests/test_checker.py` holds adversarial cases.
- Every example carries `fact_id` and `condition`
  (supporting / insufficient / contradicting). `pipeline.split_examples()`
  refuses to run if any `fact_id` appears in two splits.
- Localization ranks layers by the **relative** residual gap
  `||mu_h - mu_g|| / mean(||mu_h||, ||mu_g||)` (computed from the
  un-normalized class means; the old code used `||u||`, which is always 1)
  plus positive write mass, each max-normalized to [0, 1]. Residuals are
  captured with layer hooks, so the last layer is not measured after the
  final RMSNorm.
- Random controls are **magnitude-matched**: each reuses the winner's exact
  per-column coefficients `alpha * s_c`, so per-column update norms and
  `||Delta W||_F` per layer equal the targeted edit's (asserted at run time
  and recorded in the audit report). Modes: `random_direction` (same
  columns, random unit direction), `random_columns` (direction `u`, random
  columns), `random_both`. Seeds are explicit.
- `pipeline.py` saves `<out-dir>/direction.pt`; `audit.py` loads it, checks
  that it reproduces the winner's edited columns, and runs base, winner and
  controls in place on one model load (original weights restored exactly
  between variants). `tests/test_edits.py` covers the edit algebra,
  matching, gap normalization and activation capture on a tiny random model.
- `pipeline.load_model()` is generic `transformers`; swap in the
  device-aware loader from `loop_edit` for XPU parity.
- `results/sweep_report.json` and `results/audit_report.json` were produced
  **before** the checker, localization and control fixes above. Treat them
  as superseded and re-run.

## Sample size — do not skip this

The original weight-editing sanity check found the n=8 sweep was
underpowered by roughly 2x for even its best-behaved effect, and 10-35x
underpowered for smaller effects (boxed-rate-style deltas). Before
running the real sweep/audit:

1. Decide the smallest grounding-score delta you'd actually care about
   (e.g. 0.05 in judge probability)
2. Run the same Cohen's-h + two-proportion power calculation used in the
   earlier sanity check against that target effect size
3. Size `diagnose`/`sweep`/`test`/`holdout` accordingly — likely 25-40+
   per split at minimum, more for the `test`/`holdout` splits since those
   are what the paper's headline numbers come from

## Running

```bash
python -m pytest -q tests                      # checker + edit tests, CPU, seconds
python data.py                                 # regenerate data/examples.jsonl
python pipeline.py --model Qwen/Qwen2.5-0.5B-Instruct --out-dir results \
    --alphas 4,8,12 --ks 32,64                 # diagnose -> localize -> judge-only sweep
python audit.py --model Qwen/Qwen2.5-0.5B-Instruct --out-dir results --n-seeds 3
```

Smoke run (minutes on CPU): add `--limit-per-split 14 --max-new-tokens 48
--alphas 8 --ks 32` to `pipeline.py` and `--n-seeds 1` to `audit.py`; the
audit reuses the sweep's limit and token budget from `sweep_report.json`.
Check `diagnose_split` in the sweep report first: if either bucket is tiny,
the contrast direction is unreliable.

## Known open design decisions

- `GroundTruthChecker` is still string matching (hedge phrase list,
  clause-local negation). Before the real run, validate it against a
  hand-labeled sample, or replace it with something sturdier that is still kept completely separate from
  the judge and from edit selection — e.g. a second, independently-
  validated classifier, or (best, if feasible) a small hand-labeled
  subset you personally verify.
- Analyze "insufficient context" and "contradicting context" separately
  (each example now carries `condition`) — they
  plausibly have different failure modes (ignoring absence vs. parroting
  a negated claim) and collapsing them into one `context_entails_answer`
  bit may hide an interesting split in the results.
