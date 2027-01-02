# shift_v1 | Does one edit push every prompt in the same direction?

**Status: draft, not registered.** No code exists and nothing has been run. It becomes a registration only when the authors commit and tag it, with the code and inputs, before any study output exists. Drafted with AI assistance.

**Use: follow-up work.** It tests a middle-layer edit, which the current ICML paper does not contain. Do not delay the January 22, 2027 deadline for it.

## Question

Once later layers have processed a weight edit, does its effect still point in one shared direction, or does the direction depend on the evidence in the prompt? If it depends, does that matter for when the model stops?

## Relation to earlier work

This adapts the shared-direction test of Parekh and Hsueh (PMLR 359:946–967, 2026).

| Parekh and Hsueh | Here |
|---|---|
| Change a style word, keep the action | Apply an edit, keep the prompt |
| Displacement of the embedding | Displacement of the final hidden state |
| Does one style move every action the same way? | Does one edit move every prompt the same way? |
| Mean pairwise cosine of displacements | Same measure, split by evidence context |
| CKA reported separately | Same, descriptive only |

Their result concerns text-to-motion models. It motivates this hypothesis but is not evidence for it.

## What is already known

- A last-layer edit lowered stop probability after a fixed rejection by 51.15 points [−53.33, −48.93] on Qwen2.5-0.5B, and raised it by 1.86 [0.93, 2.80] on Qwen3.5-0.8B.
- **A last-layer edit cannot test direction.** It subtracts a multiple of one fixed vector from the final hidden state, so the direction is shared by construction. This study therefore edits a middle layer and uses the last-layer edit as a control.
- Outcomes on Qwen and SmolLM2 are known, so those models are excluded from the confirmatory test. LFM2 and TinyLlama are avoided because `geometry_v1` holds them out.
- **Blinding disclosure.** While preparing this draft, the AI assistant read a sentence in `first_v1_prereg.md` that appears to refer to a `controls_v1` outcome. It was not used here.

## Hypothesis

For a middle-layer edit, both must hold on both models:

1. **Direction depends on context.** The mean cosine between displacements from the same evidence context exceeds the mean cosine between displacements from different contexts by more than 0.10.
2. **It matters for stopping.** A direction specific to the context predicts the change in stop log odds better than one direction shared by all contexts.

## Models

| Model | Revision | Blocks | Last / middle index | Stop token |
|---|---|---:|---:|---:|
| tiiuae/Falcon3-1B-Instruct | `28ba2251970a01dd1edc7ba7dad2eb71216ccfdf` | 18 | 17 / 9 | 11 |
| h2oai/h2o-danube3-500m-chat | `c202f976c26875541e738ea978c8158fa536da9a` | 16 | 15 / 8 | 2 |

Both are non-Qwen and use a Llama-style architecture, so they are not a broad sample of designs. Use each model's own chat template. Danube3 rejects system messages, so its instruction goes at the start of the user message. No model may be replaced after registration.

## Data

Use new fictional subjects, so that models cannot answer from memory. There are four domains: bridge material, bakery closing day, school mascot and ferry departure hour. Each fact appears with supporting, insufficient and negated evidence.

- **Calibration:** 48 facts (144 prompts)
- **Evaluation:** 192 facts (576 prompts)
- **Building the edit:** the 84 original diagnostic prompts, as in `cross_v1`

Calibration and evaluation share no subjects with each other or with any earlier panel. Generate both once from a registered seed.

## Edits

Use the `cross_v1` recipe separately for each model: a direction from checker-fail minus checker-pass hidden states, and the 64 columns with the largest signed projection on it. Build one edit at the middle block (index ⌊blocks/2⌋) and one at the last block. If either diagnostic group has fewer than five answers, report that the edit could not be built.

Set the last-layer strength to α = 4. For the middle layer, choose α from {1, 2, 4, 8} so that the median displacement length, relative to the hidden state, is closest to the last-layer edit's on calibration prompts. This uses no evaluation data.

## Measurement

Feed every prompt followed by the same sentence: "The passage does not provide enough information to determine the answer." With and without each edit, record the final hidden state before normalization, and the stop log odds, after the period. The displacement is edited minus unedited. Because the last words are identical, they cannot explain a difference between contexts. Nothing is generated at this stage.

## Analysis

**Condition 1.** Compare mean pairwise cosines, using only pairs of different facts.

**Condition 2.** Predict each change in stop log odds by moving the unedited hidden state by the prompt's own displacement length, along either the calibration mean direction for its context or the shared calibration mean direction. A mean direction is the normalized average of unit displacements. Compare squared errors, averaged within each fact and then across facts.

- Resample whole facts 10,000 times (seed 0), keeping each fact's three contexts together and omitting pairs from the same original fact. Use two-sided 95% percentile intervals.
- The lower limit must exceed 0.10 for condition 1 and 0 for condition 2, on both models. Because every test must pass, no multiplicity correction is needed.
- Never pool models. If the hypothesis passes on one model only, report it as not supported across models and describe each model.
- An interval that includes the threshold is inconclusive. It is not evidence of no effect.
- No power estimate is available for this design.

**Control.** Repeat both analyses for the last-layer edit. Every displacement there lies along one line, so any context difference can come only from the sign of the push.

**Descriptive only.** Share of prompts with a negative push, CKA between edited and unedited hidden states, and results by context and domain.

## Procedure

1. Run software checks: a zero-strength edit changes nothing, weights restore exactly, and last-layer displacements lie along the edit direction within a tolerance fixed from toy inputs.
2. Build the edits, choose the middle-layer strength, and save and hash every calibration constant.
3. Take the evaluation measurements, verify hashes, then run the registered analysis once.

Use FP32. Do not look at evaluation results early, add facts or drop prompts. If a check fails, stop, keep the files, and register an amendment before retrying. The study needs 168 generated answers to build the edits, forward passes for everything else, and no human ratings.

## How to read the results

- **Supported:** at the middle layer, the edit has no single shared direction across contexts, and this affects stopping.
- **Not supported:** a context-specific direction was not established, and the earlier paper's distinction may not carry over.

Neither result would show that stopping changes cause wrong answers, or why the two Qwen models differed. The study covers two small models, synthetic passages and one edit recipe.

## Before registration

1. Try the measures on the two Qwen models first. This step is exploratory and may change the draft. Record each change.
2. Confirm the 0.10 margin, which is a judgment call made without data.
3. Read Falcon3's license.
4. Decide who writes, tests and runs the code.
