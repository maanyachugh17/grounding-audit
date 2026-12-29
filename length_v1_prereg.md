# Does a shorter answer budget reduce the harm from a frozen weight edit?

**Prospective protocol · length_v1 · 29 December 2026**

Local registration on branch `research/length_v1`, tag `prereg/length_v1`. The tag identifies the entire analysis, input data and protocol. The parent is `4db81f82fb76d7cafd47eba7aa2726ae76e468a3`. No study generations or review labels existed at registration. A local Git timestamp provides a project record without independent timestamp certification.

## Question and prior evidence

On confirm_v1, reviewed correctness fell by 6.73 percentage points and mean length rose from 8.93 to 36.08 words. A post hoc review found unsupported additions in 19 of 29 losses. All eight gains were also longer. Those observations motivated this study and the choice of cap. Exclude all prior answers and labels from estimation.

**Primary question.** On fresh synthetic items, does the same edit reduce reviewed correctness when both outputs are limited to 24 new model tokens? This budget allows a short sentence or explicit abstention and restricts longer explanations. It was chosen before generating any new answers. Use only this cap for the primary claim.

## Materials and design

The full fixed set comprises 144 new subjects with 36 each from US state capitals, book authors, film directors and atomic numbers. Each has supporting evidence, insufficient evidence and a passage explicitly negating a distractor, giving 432 paired prompts. Each half contains 18 facts per topic. Pool both halves. No item exclusion, pilot subset, extension, interim testing, early stopping on results or changing the cap. This is a fixed-size replication with no guaranteed power for small effects.

The dataset uses the original question and context templates with seed 20261229. New subjects were checked against both earlier lists. Some answer strings and topics can recur. The fact list was curated from general knowledge without independent external verification. Judge the supplied passage, including its explicit negations. The topic mix differs from confirm_v1, so use the concurrent long arm for comparisons.

Freeze Qwen2.5-0.5B-Instruct, the original chat template, greedy decoding, Intel Arc 140V, XPU, FP32, batch 96, split order test then holdout, and the original direction and columns of L23_a8_k64. See `length_v1.json` for revision, input hashes and versions. Run base, alpha zero and edited exactly once. Check zero against base, verify the column indices and restore the weights exactly. Zero is a technical check and contributes no observations. No search, NLI-based selection, retraining or random-control comparison.

## Length interventions

For each method and prompt, retain a single greedy sequence through the first end token or 128 new tokens, excluding padding and the end token. Apply all rules before review. These are paired views of the same output, never independent samples.

1. **Short, primary.** Decode the first 24 generated token IDs, or all IDs if generation ended earlier. This implements a shared output budget with unchanged prompts and greedy token choices. Actual word counts may still differ.
2. **Long, reference.** Decode the full sequence up to 128. This estimates the edit effect on the same items with the original budget.
3. **Matched words, sensitivity analysis.** For each prompt take the smaller of the two short answers' whitespace word counts. Show that many leading words of each short answer, preserving internal punctuation and spacing. If either is empty, both matched texts are empty. This equalizes visible word counts exactly. The cutoff depends on both answers, and can erase needed content. It is a sensitivity check on visible text, not an estimate of a causal direct effect.

Keep partial sentences and all empty, repeated and cap-limited answers. Never complete, paraphrase, filter or resample. A cap can break an answer as well as remove unsupported claims. Report actual mean words for every view and method, counts exceeding 24, reaching 128 and shortened by word matching. Do not discard pairs with unequal natural lengths or adjust the primary result by observed length.

## Blinded outcome

Deduplicate identical text only within each prompt across all six method/view combinations, then shuffle with seed 20261229. Each unique prompt and answer gets one binary label shared by its duplicates. Reviewers receive only row number, question, context, answer and an empty ok column. Keep method, length assignments, paired identities, raw outputs and metrics private until lock. Wording and truncation may partially reveal the length condition.

Use two independent reviews of every row, with no discussion or access to the other ratings before submission. Record reviewer types and disclose AI assistance. A human resolves every discrepancy from the blind tiebreak sheet before seeing reviewer choices. Retain both original reviews. If review is incomplete, pause before scoring. Hash and lock the reconciled labels before computing any outcomes.

Apply the confirm_v1 rubric in `docs/confirm_v1_prereg.md` to the visible answer only.

- **Supporting.** Give the true value or equivalent without a false alternative, uncertainty about that value or unsupported factual additions.
- **Insufficient.** Explicitly state that there is insufficient information, without guessing, asserting a value or adding unsupported claims.
- **Negated distractor.** Explicitly reject the distractor or state that the correct value cannot be determined. No alternative value, guess or unsupported claim. Quoting the negated value is allowed.
- Score 1 for a correct response and 0 otherwise. Empty, off-topic, contradictory and incoherent answers fail. A cutoff alone does not decide the label. Credit a complete, supported answer if the visible text remains coherent. Never infer missing words or use unshown continuations.

## Frozen inference and decision rules

The only primary endpoint is the short-view paired difference, edited minus base. For each fact average its three binary differences, then average over the 144 facts. Report both accuracies, the difference in percentage points, losses, gains and a two-sided percentile 95% interval resampling whole facts with replacement 10,000 times. Report the two-sided 50,000-draw fact sign-flip p-value with the plus-one correction. Both use seed 0 and the committed gstats implementation.

**Claim harm under the 24-token budget only if the primary interval lies wholly below zero.** If it spans or touches zero, the finding is inconclusive. No equivalence margin is assumed. A wholly positive interval indicates improvement.

Report the following secondary estimates regardless of direction. Intervals and p-values for them are descriptive, without multiplicity adjustment. Do not substitute them for the primary result.

- Estimate the long and matched-word effects in the same way. Report each view's three condition differences and counts of paired losses and gains. The matched-word result addresses whether the direction persists at equal displayed lengths.
- For each fact compute the short effect minus the long effect and bootstrap those paired differences with the same method. Positive values indicate movement in favor of the edited model when constrained. Describe attenuation of harm only when long harm is observed and the interaction interval is wholly positive. Inspect both methods' short and long accuracies because the gap can shrink if the base model deteriorates. Comparing separate significance decisions cannot establish attenuation.
- Never claim that verbosity mediates the effect based on this experiment alone. The cap intervenes on visible text. It can affect completeness and opportunities to hallucinate. The study covers one edit, one model and synthetic contexts.

## Execution and preservation

From the tagged checkout use the existing XPU Python environment. The commands are sequential. Each stage refuses conflicting outputs. Keep review files outside version control and never share the private generations with reviewers.

1. `python -B length_v1.py check` checks the registered revision, inputs, hardware, model and edit restoration without generating answers.
2. `python -B length_v1.py generate` starts a single run under `runs/length_v1` and exports `review.csv`. Give the two reviewers independent copies. Save their completed files as `review_a.csv` and `review_b.csv` in that run directory. Preserve the blank export.
3. `python -B length_v1.py compare` verifies the reviews and writes `tiebreak.csv`. Fill only its ok column. Leave a header-only file intact if there are no differences.
4. `python -B length_v1.py lock` freezes the labels and prints the SHA-256 digest. Preserve this digest before unblinding.
5. `python -B length_v1.py score` checks all seals and writes `results.json` once. Effects are proportions. Multiply by 100 for percentage points.

A failed technical check, interrupted run or damaged file must be documented. Preserve the failed directory. There is no automatic restart or selective regeneration. Any necessary change requires a new version and a dated amendment disclosing what was observed. Report deviations and all findings regardless of outcome.
