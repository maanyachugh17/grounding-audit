# Which edited errors did the stopping intervention repair?

Post hoc analysis of the original locked rescue_v1 and cross_v1 studies and existing eos_v1_a1 and cross_v1 probes. No model rerun, relabeling, or replacement with length-control ratings. The preregistered cross_v1 joint test remains failed.

## Coverage and outcomes

Each row below covers 144 prompts. Harm counts baseline-correct to edit-incorrect transitions. Gains compare rescue against edit. Recovered counts gains that reverse a harm. Stops and extensions count prompts on which the baseline gate forced either action. No rescue losses occurred. All gains involved a forced stop.

| Model | Evidence | Baseline correct | Edited | Rescued | Harm | Gains | Recovered | Stops | Extensions |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen2.5 | Supporting |143|139|139|5|0|0|35|0|
| Qwen2.5 | Insufficient |9|6|6|3|0|0|100|0|
| Qwen2.5 | Negated |39|2|15|37|13|13|39|0|
| Qwen3.5 | Supporting |144|144|144|0|0|0|21|1|
| Qwen3.5 | Insufficient |109|91|105|25|14|13|54|0|
| Qwen3.5 | Negated |44|39|40|6|1|1|37|2|

Each model had two scripted probes on each negated prompt (rejection and uncertainty), one on each supporting prompt and none on insufficient prompts. Only 14 of 28 rescue gains had a same-prompt probe. The other 14 are all on Qwen3.5. The sole Qwen3.5 negated gain showed a 3.27 percentage point rejection EOS decrease despite an average increase of 1.86 points. A single observation cannot validate a predictor.

## Local probabilities, decisions, and outcomes

Drop means unedited minus edited probability summed over both stop IDs. A positive drop indicates suppression. The discrete switch uses the registered repetition penalty. Forced stop refers to the separate free-generation intervention. AUC measures the chance a randomly chosen positive outranks a negative, with half credit for ties. No predictor was trained. All rankings are in-sample descriptions.

| Model | Script | Mean drop, pp | Script stop to continue | Reverse | AUC for forced stop from drop |
|---|---|---:|---:|---:|---:|
| Qwen2.5 | Rejection |51.15|108|0|0.626|
| Qwen2.5 | Uncertainty |49.25|51|0|0.466|
| Qwen2.5 | Support |36.47|48|0|0.725|
| Qwen3.5 | Rejection |−1.86|0|3|0.615|
| Qwen3.5 | Uncertainty |8.81|0|0|0.761|
| Qwen3.5 | Support |4.11|1|0|0.743|

Qwen2.5 rejection EOS probability fell on all 144 prompts. All 13 gains were in the 108 scripted stop-to-continue cases, but 95 of the 108 did not gain. The uncertainty script on those same prompts switched on 51 cases and captured just one gain. Qwen3.5 had no scripted rejection stop-to-continue switches, yet 37 actual forced stops on negated prompts. Neither checkpoint's edited answers began with the exact full scripted rejection or uncertainty text on any negated prompt, using case- and punctuation-sensitive matching. This measures literal overlap only. It cannot distinguish paraphrases or show that teacher forcing itself caused a discrepancy.

## Recoverability among the 37 Qwen2.5 negated regressions

The rejection EOS drop averaged 58.32 points among 13 recovered errors and 50.55 among 24 unrecovered errors. The corresponding uncertainty drops were 45.87 and 46.67. Edited length medians were 115 and 32.5 tokens. The cap was 128.

| Ranking signal | AUC | Exploratory 95% bootstrap interval |
|---|---:|---:|
| Longer edited answer |0.849|0.716–0.955|
| Larger rejection probability drop |0.792|0.625–0.929|
| Larger uncertainty probability drop |0.455|0.234–0.679|

Length minus rejection AUC was 0.058 (paired interval −0.087 to +0.212). No reliable winner. Among 312 recovered–unrecovered pairs, both ranked 220 correctly, only length ranked 41 correctly, only the probe ranked 23 correctly, both missed 20 and 8 had ties. Restricting to lengths within 10 tokens left 32 overlapping pairs covering 12 recovered cases and a rejection ranking of 0.469. This arbitrary post hoc restriction is sparse and changes the population. It neither estimates causal mediation nor rules out added information. Edited length is observed after generation and cannot serve as an advance forecast.

Across all 144 negated prompts, the Qwen2.5 rejection drop ranked rescue gains at 0.677 and edit harm at 0.544. The stronger 0.792 result conditions on already knowing the edit harmed correctness. Ten of the 13 gains involved books, three films. Comparing only pairs sharing domain and question template yielded 0.721 across 61 pairs covering 12 of 13 recovered cases. Pairs are dependent.

## Interpretation and next test

The fixed probe measured a local response to a chosen prefix. Its relationship to the free-generation decision varied by script. The data do not show a universal failure of teacher forcing or a validated predictor of correctability. Separate detecting a change in stopping from determining whether that change helps.

Before a new confirmatory run, freeze fresh facts, multiple scripts on all three evidence types, and an independent calibration set. Compare summed probability and penalty-adjusted stop margin on identical scripted and naturally reached prefixes. Include a length-only baseline for retrospective diagnosis and a separate pre-generation baseline. Compare held-out performance with and without probe features. Preserve the constant-bias and sentence-boundary controls. The saved probes lack full logits for reconstructing the exact greedy margin.

## Reproduction

The outcome and probe CSVs each contain 864 rows. Join by model and item, never by fact alone. Probe rows duplicate the negated outcome across two scripts. The scripts verify hashes for private generation files and locks, EOS receipts, factual alignment, original accuracies, transition totals, and probe effects. Percentile intervals resample positives and negatives separately 10,000 times with seed 42, one negated prompt per fact, preserving paired scores. No multiplicity or discovery-selection correction. Run explore_eos_pairs.py from the outputs folder in the original workspace without flags for diagnostics. The optional --export creates CSVs exclusively. Run eos_length_check.py alongside the probe CSV for the paired length check.
