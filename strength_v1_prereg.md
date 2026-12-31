# strength_v1 | Predicting repetition as edit strength increases

## Registration and prior information

Branch research/strength_v1, annotated tag prereg/strength_v1, parent f9adb6cef8c8ba749dbf222bca9c8034fdcd6a52. Freeze this plan, implementation and source hashes locally and publish before any new study forward passes. Preflight permits reading archived inputs, validating earlier sequences, preparing token IDs, applying the seven edits and forwarding unrelated toy prompts. Do not inspect new study results during collection.

The prior 1,440-candidate search, Qwen studies and SmolLM2 transfer informed this design. In particular, the SmolLM2 endpoint at alpha 8 had 420 exact loops among 432 responses and no natural stops, and the baseline had zero such loops. The detector was developed after seeing earlier blinded examples. All alpha 0 and 8 generations are historical calibration data, including any endpoints not previously summarized. Neither endpoint counts as prospective validation. Shared subjects, known outcomes, and selection of the intervention limit generalization.

## Fixed design

Use first_v1.panel in fixed order, 144 facts by supporting, insufficient and negated evidence, 432 prompts per cell. Use the following cached checkpoints and the original model-specific directions and 64 columns. No new fitting of directions, layer search, candidate tuning, prompt exclusions or optional expansion.

| Checkpoint | Revision | Final layer, zero based | Direction source |
|---|---|---:|---|
| Qwen2.5-0.5B-Instruct | 7ae557604adf67be50417f59c2c2f167def9a775 | 23 | confirm_v1 |
| Qwen3.5-0.8B, nonthinking | 2fc06364715b967f1860aea9cf38778875588b17 | 23 | cross_v1 |
| SmolLM2-360M-Instruct | a10cc1512eabd3dde888204e902eca88bddb4951 | 31 | smol_first_v1 |

Grid in order is 0, 0.5, 1, 2, 4, 6, 8. Reuse full responses at 0 and 8 from first_v1 and smol_first_v1 with verified seals. Generate 6,480 new full answers at the five interior strengths. The entire grid covers 9,072 responses. Data for one cell consist of one deterministic generation per prompt. Use original prompt templates, native tokenizer, same GPU and package versions, FP32 eager Intel Arc 140V, batch eight, left padding, penalty 1.1, greedy decoding, cap 128 and the registered two stop tokens per model. See strength_v1_inputs.json, length_v1.json and the parent code for hashes and settings. A stop marker is excluded from response content. Preserve empty and capped answers.

Scale the same down-projection update from a restored baseline each time. Verify columns, placement, exact restoration and weight fingerprints. Record the Frobenius norm of the realized change divided by the Frobenius norm of the original final down-projection, computed on CPU in float64, and verify it at generation. No scaling by hidden width or refitting. Relative change is effectively proportional to alpha within a checkpoint and cannot explain separate effects of both within that model.

## Outcome and onset

The primary behavioral outcome is an exact loop anywhere in a full decoded answer. Case-fold, extract Unicode word runs with Python's word-character pattern and ignore punctuation. Flag a contiguous block of one or more words repeated consecutively at least three times and spanning at least 12 words in total. Use the previous SmolLM2 detector. The broader sensitivity measure is this flag or any four-word sequence seen at least four times, overlapping allowed. Count each response once. This proxy can miss nonidentical repetitions or flag intentional lists.

For each checkpoint report the earliest grid point with exact-loop prevalence at least 10% (44 of 432). Report 50% (216 of 432) separately as severe. These are operational reporting thresholds chosen before the new sweep. Show every point, including reversals. If baseline already crosses, report present at baseline. If never reached, report no observed crossing. No monotonicity assumption or continuous threshold estimate. A crossing at 8 uses known data. Only the five interior points test new predictions. Give marginal 95% bootstrap intervals for rates and the bootstrap distribution of the first 10% crossing, including no crossing.

Report separately the broader flag, number of natural terminations, cap hits, mean content tokens, empty responses, core and ok counts. Give exact-loop, cap, core and ok counts by condition. Looping and failure to stop are distinct outcomes. Keep looped responses in correctness analyses.

## Primary prediction test

Can identical-prefix EOS measurements improve forecasts of exact-loop prevalence on unseen edit strengths for these three fixed models? This is endpoint-calibrated interpolation, conditional on prior generations. It does not test zero-shot prediction on an unseen model.

Before any interior free generation, measure all seven strengths at two frozen prefixes per item and model (18,144 next-token evaluations). No generated interior sequence may enter a predictor. Use the original prompt followed by either all archived baseline content IDs without stop marker, including any capped or empty case, or the first scripted answer in trajectory_v1.scripts. The script supplies the supported value, an explicit insufficiency statement or rejection of the distractor. Prefixes are identical across strengths within checkpoint and type. Use single-sequence, teacher-forced, uncached evaluation. Measure summed raw softmax mass of both stop IDs, individual probabilities, raw log odds, raw greedy stop and penalty-adjusted greedy stop via eos_v1.metrics. Only the mean raw stop mass on the natural baseline prefix enters the primary forecast. Scripted measurements and the remaining metrics are descriptive.

Let R0 and R8 be archived loop rates and P(a) the mean natural-prefix stop mass, evaluated separately for each checkpoint. Forecasts are aggregate rates.

- Linear comparator L(a) = R0 + (R8 - R0) * a / 8.
- EOS forecast F(a) = R0 + (R8 - R0) * clip((P(0) - P(a)) / (P(0) - P(8)), 0, 1).
- If P(0) - P(8) is below 0.01, set F equal to L for all strengths for that checkpoint. This guards against an unstable or reversed calibration. Flat endpoints yield identical forecasts. No dropping ties or choosing between predictors after scoring.

Write both curves and their input hashes to a sealed file after all probes. Print and retain its SHA-256 receipt before generation. Every generated cell must reference the same seal. Report forecast and observed curves, each first 10% crossing and per-model mean squared error improvement. A rate forecast win does not itself establish accurate threshold prediction.

The single primary statistic is mean squared error of L minus mean squared error of F, averaging equally over the 15 unseen model-strength cells, in squared probability units. Positive favors F. Resample the 144 facts with replacement jointly across models, conditions, strengths and measurements, 10,000 multinomial draws with NumPy default_rng seed 0. Recalculate anchors, mean probabilities, fallback, predictions and rates in every draw. Support improved rate prediction only if the point estimate and lower bound of the two-sided 95% percentile interval are positive. A wholly negative interval with negative estimate favors the comparator. Otherwise inconclusive. Treat uncertainty as fact sampling for these fixed models, with dependence across related facts a limitation. No model-population inference.

## Secondary and exploratory analyses

For each model contrast mean loop incidence at 4 and 6 against mean incidence at 0.5 and 1, paired by item then averaged within fact. Alpha 2 remains in prediction and curves. Use length_v1.summarize with 50,000 two-sided paired fact sign flips, plus-one correction, 10,000 paired percentile bootstrap draws and seed 0. Sign flips assume independent sign-symmetric fact differences under the null. Apply Holm at 0.05 across these three secondary tests. Report direction, raw and adjusted p, estimate and marginal interval. A high-low contrast does not prove a sharp transition. No substitution for the primary prediction test.

Exploratory checkpoint transfer leaves one model's loop outcomes out at a time. For each of its five interior points, interpolate each other model's observed seven-point curve linearly against relative edit norm, clamping outside its range to the closest endpoint, then average the two predictions. Compare mean absolute error to the same procedure using alpha. Report all folds in the fixed order above. These retrospective folds share prompts and have only three models. All other comparisons, including correctness and cap trends, are descriptive. No causal claim about EOS, universal safe strength or model-independent threshold.

## Review, integrity and execution

Use untouched first_v1_rubric.md on full responses. Deduplicate only identical displayed strings for the same item in the entire grid, reshuffle with SystemRandom and rerate both endpoints with the new answers. Do not reuse earlier ratings. Obtain two fresh independent, blinded reviews in separate blank copies. Prefer previously unexposed humans. If AI-assisted, use isolated fresh sessions, log exposure and disclose AI involvement. Human validation of both ordinary and looped responses is recommended. Show a human adjudicator every disputed question, passage and full answer without initial ratings, model, dose, suggestions or interpretations. Preserve agreed fields, document deviations before changing procedure, and lock before scoring. No label may alter automatic loop or stop outcomes.

From the tagged checkout with the original caches and sibling worktrees, set HF_HUB_OFFLINE=1. Use python -B strength_v1.py with each command below. For MODEL substitute qwen25, qwen35, smol360 in order, one process at a time.

1. Run check MODEL for each, then init once.
2. Run probe MODEL for each, then forecast once. Retain the printed hash. Keep probes and predictions private through review.
3. Run generate MODEL for each. A clean interruption can resume at a sealed dose boundary. Recompute an interrupted in-memory dose only if no file for it was written. Stop on failed integrity checks or partial writes. Preserve all artifacts and document an amendment before retrying an integrity failure.
4. Run export once. Release only review.csv and first_v1_rubric.md. Keep runs/strength_v1 private. Pause for review.
5. Save review_a.csv and review_b.csv. Run compare. Preserve tiebreak.csv and complete adjudicated.csv on a separate copy. Run lock and then score after adjudication and authorization.

Use python -B -m pytest -q -p no:cacheprovider test_strength_v1.py test_smol_first_v1.py test_first_v1.py test_controls_v1.py. Diagnostics and pilot checks do not generate any study answers.
