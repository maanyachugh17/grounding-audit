# geometry_v1 | Does stop probability add predictive value beyond geometry?

## Scope and independence

Local branch research/geometry_v1 and annotated tag prereg/geometry_v1 on parent f9adb6cef8c8ba749dbf222bca9c8034fdcd6a52. Publish both before running the study. This is a new experiment. It imports no strength_v1 code, observations, ratings, predictions, probes or mappings. Earlier unblinded Qwen and SmolLM2 results, including the previously observed SmolLM2 loop rate at high strength, motivated the choice of source families and the detector. Earlier labels and loop rates do not enter fitting. All new outcomes are unknown at registration. Prior checks used unrelated toy inputs, shape and identity checks, deterministic tokenization and synthetic statistics only.

The single confirmatory question is whether adding EOS probability to fixed geometric summaries reduces prediction error for exact repetition prevalence at seven edit strengths on two held-out checkpoint families. All forecasts are made before generating any target-panel answer. This tests a specified representation and learner. The stop probabilities themselves are functions of hidden states and readout weights. Improved prediction would establish neither a causal stopping mechanism nor information independent of every geometric representation.

## Families, splits and budget

| ID | Checkpoint | Use | Last block index |
|---|---|---|---|
| q25 | Qwen/Qwen2.5-0.5B-Instruct | fit | 23 |
| q35 | Qwen/Qwen3.5-0.8B, nonthinking template | fit | 23 |
| smol | HuggingFaceTB/SmolLM2-360M-Instruct | fit | 31 |
| liquid | LiquidAI/LFM2-350M | held out | 15 |
| tiny | TinyLlama/TinyLlama-1.1B-Chat-v1.0 | held out | 21 |

Here family denotes checkpoint lineage. SmolLM2 and TinyLlama share a Llama-style architecture. Report both targets separately and do not claim two entirely novel architectures or statistically representative model sampling. The two Qwens receive a quarter of source weight each and SmolLM2 receives half. No target model outcome, even the baseline or strongest dose, may determine preprocessing, coefficients, model selection, calibration or stopping. No substitution of families, exclusions, dose tuning or interim analysis. If any checkpoint fails integrity checks, preserve files, stop and document an amendment before proceeding.

Every run uses the original Intel Arc 140V environment, offline model revisions, stop sets, weight fingerprints, input hashes and dependency versions in geometry_v1_inputs.json. One FP32 eager model at a time. Native chat formatting, explicit context-only instruction, no duplicate special tokens, left padding and masked positions. TinyLlama gets one beginning marker if absent. Tokenize suffixes separately without special tokens and append IDs to the frozen prompt. The two Qwens and SmolLM2 retain their original two terminal IDs. LFM2 and TinyLlama use their native single EOS. The same stop set defines summed probability and ends decoding.

Use the fixed panel function in geometry_v1.py. Fictional station colors, museum opening months, ship home ports and archive floor numbers have controlled values. Each subject has supporting, missing and negated evidence in order, with one shared question. Source and target use disjoint 96-subject panels (288 prompts each). All target checkpoints share the target panel. A third disjoint set of 24 subjects gives 72 diagnostic prompts for constructing edits. Eight further subjects are reserved for toy checks. Frozen seeds are 109 for subject assignment, 9815 for source values, 9816 for target, 9817 for diagnostics and 9818 for toys. The same templates and candidate answers can recur across panels. New subjects and model transfer vary together.

Run alpha 0, 0.5, 1, 2, 4, 6, 8, including baseline and strongest in both training and testing. This gives 6,048 source and 4,032 target free generations. Decode all 10,080 in batches of eight, greedily with the inherited 1.1 repetition penalty and 128-content-token cap. No early termination of the sweep. Empty, capped and duplicate outputs remain in their assigned cells. This experiment has an automatic repetition endpoint. No human correctness ratings are needed.

## Intervention and measurements

For each checkpoint use only scripted teacher forcing to construct a direction. At each diagnostic prompt the positive suffix is the supplied value on support, explicit abstention on missing evidence or explicit rejection on negation. The negative suffix asserts the distractor. Take the unit-normalized difference of mean final-block output vectors (foil minus positive) at the last supplied token before final model normalization. No answer generation or selection based on outcomes. This differs from the earlier free-generation-based directions. Script wording and length are possible confounds. All checkpoints use this one procedure to keep target fitting label-free.

Apply the original sparse projection subtraction to the 64 columns with largest signed projection on that direction in the final feed-forward output matrix (w2 for Liquid, down_proj otherwise). Subtract alpha times the projected component in each selected column. Verify selection consistency and exact restoration after every edit. This adapts the geometry motivation of [Liu, section 4](https://arxiv.org/html/2606.19831v1#S4) to an input-dependent matrix edit. It is a different intervention and prediction target.

At the boundary of the correct scripted suffix for each evaluation prompt, collect the last pre-normalization residual r and raw logits, with and without each edit. Identical token sequences and no sampled target prefix. All predictors share the same observations. Record the following features.

- G uses alpha, the relative Frobenius norm of the realized matrix update, the norm of residual displacement divided by baseline residual norm, one minus cosine similarity of edited and baseline residual, and the cosine of the baseline residual with the edit direction.
- E uses baseline softmax mass on the registered stop set and its signed decrease under editing, before any generation penalty. GE is G plus E. The primary comparison is G versus GE.
- D uses KL from baseline to edited vocabulary distribution and edited minus baseline entropy in nats. GD and GDE evaluate incremental prediction over generic disruption descriptively.
- A uses alpha only. E alone and Gcontrol are also descriptive. Gcontrol appends baseline mass and signed mass decrease of the non-stop token closest in baseline probability to total stop mass for that prompt, breaking ties by lowest token ID. Match quality can vary. These secondary comparisons cannot replace the primary test.

## Forecasting and inference

One binary label per full answer. Case-fold decoded text, extract Unicode word runs and ignore punctuation. An exact loop is any contiguous word block repeated at least three times consecutively covering at least 12 words in total. Count even if the response stops. This detector can miss approximate loops and flag intentional repetitions. Report natural stops, cap hits, empty texts and mean token counts separately. Keep rates and crossings distinct.

Fit each model using source data only. Pool all prompt-strength observations with the fixed family weights above and equal weights within checkpoint. Standardize using weighted source means and population SD, replacing SD below 1e-10 with 1. Fit logistic regression by L-BFGS-B from zero with weighted mean binary log loss plus 0.005 times the squared coefficient norm, including intercept. Fixed penalty permits a finite fit even with no positive labels. Report any constant source or target labels as a limitation. No hyperparameter search, feature pruning, recalibration or target normalization. Store coefficients, transforms and every target probability for all seven predictors in one sealed forecast. Record the hash before target generation and require it in every target cell. No target outcome may have been generated for any strength before this seal.

For each target and dose, average the predicted probabilities across its 288 prompts and compare with observed loop prevalence. The primary error is the unweighted mean of squared rate errors across 14 cells. The sole primary contrast is MSE(G) minus MSE(GE), positive favoring EOS. Estimate a marginal two-sided 95% percentile interval using 10,000 paired subject-cluster bootstrap draws (NumPy default_rng seed 0, multinomial counts). Resample 96 target subjects jointly over their three conditions, both targets, every dose and predictor. Recompute predicted and observed rates before squaring. Keep fitted source models fixed. This uncertainty is conditional on those models, fits and templates.

Declare support for incremental predictive value across these two families only when the pooled delta and lower interval bound are positive AND both target-family deltas are strictly positive. A pooled improvement concentrated in one target fails this criterion. Otherwise report failure to establish the claim, including any direction conflicts. A zero-crossing interval does not establish equivalence. Report all target curves, per-family MSE and delta, pooled MSE and per-answer Brier scores. Descriptively report first tested strength reaching 10% (29 of 288) and 50% (144 of 288) in actual and predicted rates. Record no crossing when absent. Report any reversals. No threshold claim follows automatically from lower MSE.

## Execution

Use the local model cache and the registered checkout. Run python -B -m pytest -q -p no:cacheprovider test_geometry_v1.py test_smol_first_v1.py test_first_v1.py test_controls_v1.py. The following commands use python -B geometry_v1.py followed by the indicated arguments.

1. Run check for each ID, then init once.
2. Run probe for q25, q35, smol, liquid and tiny separately. These are fixed-prefix passes only.
3. Run generate for q25, q35 and smol only.
4. Run forecast once. Retain its SHA-256 before any target decoding. Keep all measurements and predictions private.
5. Run generate for liquid and tiny separately. The code checks the forecast and source hashes before loading each target.
6. Verify cell and forecast seals. Run score once after explicit authorization. Report every result under the rules above.

The driver run_geometry_v1.ps1 separates check, setup, source, forecast, target and score stages. It accepts a Python executable. A clean interruption during generation may resume after fully sealed cells, recomputing only an in-memory cell with no file. Partial files or integrity failures require investigation and a documented amendment. All run outputs are exclusive writes under runs/geometry_v1 and are excluded from Git.
