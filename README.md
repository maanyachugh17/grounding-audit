# grounding_audit

**[Current ICML collaborator brief](ICML_HANDOFF.md)** · December 29, 2026. Both checkpoints completed controls_v1 generation. Review adjudication is paused with 70 differences. No control scores are available. See the [review deviation](reports/controls_v1_review_deviation.md).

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
- `judge.GroundingJudge` needs `sentence-transformers` installed
  (`pip install sentence-transformers`) and will download
  `cross-encoder/nli-deberta-v3-base` on first use (label order
  [contradiction, entailment, neutral] verified against the checkpoint's
  config `id2label`).
- `pipeline.load_model()` is generic `transformers` — swap in your
  existing device-aware loader (`--device auto`, XPU-first) in place of
  this if you want parity with `loop_edit`'s hardware handling.
- `audit.run_audit()` expects the contrast direction tensor `u` attached
  to the winning candidate as `winner["_u"]` before calling — it isn't
  JSON-serializable, so `pipeline.py`'s sweep report doesn't carry it.
  Either re-run `diagnose` + `contrast_direction` right before the audit
  (cheap, deterministic given the same diagnose split) or pickle `u`
  alongside the JSON report.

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

## Suggested first run (today)

1. `python data.py` — generates the small synthetic pilot set
2. `python pipeline.py --model Qwen/Qwen2.5-0.5B-Instruct --device cpu`
   (or whatever small model you have locally) — confirms diagnose,
   contrast, localize, edit, and sweep all run without crashing
3. Inspect `results/sweep_report.json` (keys: `baseline`, `diagnose_split`, `candidates`; each candidate carries `delta_vs_baseline`) — sanity-check
   that grounded vs. hallucinated buckets in `diagnose()` aren't wildly
   imbalanced (if everything lands in one bucket, `contrast_direction`
   can't produce a meaningful `u`)
4. Only after that: expand the dataset, size it properly, and run
   `audit.py` for real

## Known open design decisions

- The current `GroundTruthChecker` hedge/assertion detection is a crude
  string-matching heuristic. Before the real run, consider replacing it
  with something sturdier that is still kept completely separate from
  the judge and from edit selection — e.g. a second, independently-
  validated classifier, or (best, if feasible) a small hand-labeled
  subset you personally verify.
- Decide up front whether "insufficient context" and "contradicting
  context" cases should be analyzed separately in the audit — they
  plausibly have different failure modes (ignoring absence vs. parroting
  a negated claim) and collapsing them into one `context_entails_answer`
  bit may hide an interesting split in the results.
