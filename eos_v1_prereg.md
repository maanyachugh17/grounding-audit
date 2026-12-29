# Does the frozen edit reduce stopping probability after a correct rejection?

## Technical amendment A1 before any edited measurements

The initial attempt at commit 219ec9e79530c3fd842f6c813a5ce67a23874d3e started on 2026-12-29 at 08:09:40 UTC and aborted at exact baseline versus alpha-zero metric equality. Only start.json was written. The size and source of the mismatch are unknown. The original attempt stays in runs/eos_v1. No active edit measurements were made or outcomes inspected.

For a single technical retry, use PyTorch deterministic algorithms, one CPU intra-op thread and eager attention for all states, with an additional fingerprint check at alpha zero. These settings passed two exact comparisons on 16 synthetic sequences. Retain exact score equality, original XPU, FP32, all prefixes, estimands and decision rules. Use the new annotated tag prereg/eos_v1_a1 and exclusive directory runs/eos_v1_a1 in place of the original execution locations below. Publish this amendment before restarting. The original tag is unchanged.

## Registration and scope

Local prospective registration for the EOS measurement on branch `research/eos_v1`, annotated tag `prereg/eos_v1`, parent `e9b206b51943aceb6e8a5a8d7c5882026ef307e9`. The commit freezes inputs, code, tests and inference. This local tag has no independent timestamp certification.

This is a follow-up on previously analyzed stimuli. In length_v1, among all 144 negated prompts, 6 baseline and 64 edited generations continued past 24 tokens. On the 17 prompts both answered correctly by that point, the counts were 0 and 15. Those observations motivated the hypothesis. No study logits or stopping probabilities were measured for this assay before registration. No selection by previous answer, correctness, length or continuation is allowed.

## Fixed intervention

Use all 144 length_v1 facts across both splits in file order. Each fact receives three separate probes. The sole primary probe is the original negated-distractor prompt with the assistant prefix "The {attribute} is not {distractor}." Attribute is capital, director, author or atomic number. The period is included. For example, the sodium prefix is "The atomic number is not 12."

Two secondary probes per fact assess sensitivity to wording and context.

- Same negated prompt with "The passage does not provide enough information to determine the answer."
- Corresponding supporting prompt with its recorded gold value followed by a period.

Use the inherited chat template including the assistant header. Append the answer without trailing space, newline or end marker. Confirm that joint encoding matches concatenated token IDs. Freeze all 432 sequences in eos_v1_inputs.json. Feed the exact same IDs to each model state and score the next token immediately after the final period. No sampling, generation, rolling cache, padding or prefix search. Batch size one. No pooling across probes.

Inherit length_v1.json model revision, versions, fingerprint, data and direction hashes, Intel Arc 140V XPU and FP32 evaluation. Use Qwen2.5-0.5B-Instruct at baseline, alpha zero as a technical control, then L23_a8_k64 with the original direction and columns. Require exact equality of zero and baseline metrics, bitwise layer restoration and the original final fingerprint. Stop on any mismatch, missing pair or nonfinite logits. Preserve failed attempts and document any technical amendment before retrying. No interim analysis, exclusions, adaptive sample size or second study run.

## Primary endpoint and decision

For each prefix use a full-vocabulary softmax of the raw final-position logits in CPU float64. Sum the probabilities of both configured generation terminators, 151645 (end of turn) and 151643 (end of text). Ignore occurrences in the input when deciding whether to stop. Measure the next token only. The estimand is the mean across 144 explicit rejections of edited minus baseline stop probability. Multiply by 100 for percentage points.

Report both means, difference, counts lower, higher and tied, and a two-sided percentile 95% paired interval from 10,000 whole-fact bootstrap samples. Also report a two-sided 50,000-draw fact sign-flip p-value with plus-one correction. Use the inherited gstats functions, seed 0 for each. The interval alone governs the claim. An upper limit below zero supports suppression at these fixed prefixes. A lower limit above zero supports increased stopping. Otherwise the result is inconclusive. This is a fixed benchmark with no minimum detectable effect guarantee. Resampling describes sensitivity to fact composition and the sign-flip test assumes symmetric paired differences under the null.

## Secondary diagnostics and limits

Report the same probability summaries on both secondary probes. For all three probes also report paired means, differences and direction counts for each stop ID, combined stop log odds (logsumexp of stop logits minus logsumexp of all other logits), raw greedy stop and greedy stop under the inherited 1.1 repetition penalty. Apply the penalty once to each distinct input ID including the prompt, multiplying negative logits and dividing nonnegative ones. Argmax uses the first maximum. For binary indicators, lower counts are stop-to-continue switches and higher counts the reverse. Secondary results are descriptive without multiplicity adjustment. They cannot replace the primary endpoint.

A drop identifies a change in conditional stopping propensity under a weight intervention with the text fixed. It can arise from stronger competing continuation tokens. It does not isolate an EOS-specific circuit, establish mediation of correctness losses or show that free-running generations reach these prefixes. A probability shift need not flip a greedy decision. Supporting probes also change wording and context. This study reuses facts and covers one edit and checkpoint.

## Execution

From the clean tagged checkout in the original XPU environment, run `python -B test_eos_v1.py` for synthetic tests and `python -B eos_v1.py check` for input and hardware verification. Only `python -B eos_v1.py run` starts the study. The runner creates runs/eos_v1 exclusively, records the registration and input hash, and saves paired.json, results.json and a completion record with both hashes. Verify completion before reading results.
