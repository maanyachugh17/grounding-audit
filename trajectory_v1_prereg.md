# trajectory_v1 | Does prefix choice change how well EOS suppression ranks rescue gains?

## Status and prior knowledge

Local registration on research/trajectory_v1, annotated tag prereg/trajectory_v1, direct parent d9b0ed6a9203b7d3d82e15517d6a33ae1ae6eddf. This fixes a retrospective analysis before new study forward passes. It has no independent timestamp until publication. This is neither blind nor a fresh replication. Before registration we inspected existing outputs, labels, probe results, prompt coverage and exploratory associations, verified tokenization and ran synthetic XPU and statistical checks. We did not measure new evaluation logits. Keep the original failed cross_v1 joint replication unchanged.

Prior results shaped this design. Qwen2.5 had 13 gains on negated items. Qwen3.5 had one there and 14 on insufficient evidence, where earlier probes were missing. The original rejection EOS shift reversed across checkpoints. On 37 Qwen2.5 negated regressions, the known retrospective ranking AUCs were 0.792 for rejection suppression, 0.455 for uncertainty suppression and 0.849 for edited length. Neither model's edited negated answers started with the complete scripted rejection. Our primary population now includes unchanged and initially wrong items. We study association with gains, not advance forecasting, mediation, or an independently validated mechanism.

## Frozen population

Use the original rescue_v1 Qwen2.5-0.5B-Instruct and cross_v1 Qwen3.5-0.8B nonthinking runs. All 432 items per checkpoint, 144 shared facts with supporting, insufficient and contradicting evidence, including all capped and forced-continuation cases. Never import subsequent matched-cut ratings. Verify the source digests in trajectory_v1_sources.json including private token IDs and both original locked decision arrays. Join via original ordered item index and decoded answer within each private mapping. No relabeling, exclusions, extra model search, or new generations. Keep source files read-only.

Use the inherited frozen revisions, fingerprints, eager FP32 Intel XPU inference, 128-token source cap, both registered stop IDs per checkpoint, and each model's own frozen L23 alpha 8 k 64 edit. Verify zero edit, chosen columns, and restoration. Use single-example full forward passes without cache on each exact prompt plus prefix. Both checkpoints are evaluated separately; each baseline and edit pair receives identical IDs. Replaying a naturally generated prefix still uses teacher forcing. This compares prefix selection, not two inference algorithms. Replay logits can differ numerically from original cached and batched decoding.

## Fixed anchors

Use only prompt, passage, dataset attributes and the stored edited output for prefix selection. No correctness labels, rescue text, gate switches, model scores or search for the best boundary. One observation per item per anchor.

* Primary script on negated prompts is the original rejection, The {attribute} is not {distractor}. On insufficient evidence it is The passage does not provide enough information to determine the answer. On supporting prompts it is the gold value plus period.
* Alternate is the original uncertainty sentence on negated prompts, This information is not provided in the passage. on insufficient evidence, and According to the passage, the answer is {gold}. on support. Exact strings in scripts().
* Natural is the shortest prefix of the edited token IDs reaching the first period, exclamation mark or question mark followed by optional closing marks and whitespace or end, using boundary(). With no such match use the full emitted answer without EOS. Keep abbreviations, fragments, caps and fallback cases. This is a punctuation heuristic; report fallback counts. The full text is used to locate boundaries, so this is retrospective.
* Equal-token diagnostic compares both the primary script and original edited answer truncated to the smaller of their two full response token counts, separately per prompt. This may interrupt content. It does not guarantee semantic alignment.

At every anchor compute the raw softmax mass over both termination IDs and the margin of the best termination logit over the best nonterminal logit after the inherited 1.1 repetition penalty on unique prompt and answer IDs. Also record the penalized greedy stop indicator. Score suppression as baseline minus edited for each measure. Positive means lower under the edit. Retain full paired measurements locally.

## Single primary contrast

Outcome is a locked incorrect edited answer becoming correct under rescue, regardless of baseline correctness. Compare natural minus primary scripted AUROC for raw probability suppression. Use only gain versus nongain pairs within the same checkpoint and evidence condition. Pool concordant counts with half credit for ties and divide by the total eligible pairs. This weights cells by their number of pairs. Cells without both classes are undefined, contribute zero pairs, and remain in the report. Only three cells have gains, with very uneven support. No cross-condition or cross-model pairs. There are 13 x 131 + 1 x 143 + 14 x 130 = 3666 pairs sharing just 28 positives.

Use a paired fact-cluster percentile bootstrap with 10,000 multinomial resamples of 144 sorted facts, NumPy default_rng seed 0. Share multiplicities across all cells and both prefix choices, recomputing numerator and denominator. Omit only draws with no eligible pairs and report valid draws. Report the difference, 2.5th and 97.5th percentiles. Describe evidence favoring the natural anchor on this benchmark only if the lower bound exceeds zero. Report a reversed interval or inconclusive result as observed. No substitution, tuning or multiplicity-adjusted claims. The interval does not account for prior exploration or model selection.

## Descriptive checks and limitations

Report each cell and pooled AUROCs for all anchors, measures, edited length and natural prefix length (longer ranks higher). Repeat descriptively for actual forced stopping and baseline-correct to edit-incorrect transitions. No claims of improved prediction over length based on this contrast alone. Length, wording, answer completeness and proximity to natural termination can differ. Greedy disagreement does not establish harm. The edited path is itself affected by the edit. Existing AI-assisted labels and grouped adjudications are reused. A fresh experiment needs new facts, independent ratings, more edits and direct controls for length.

## Execution

From this tagged checkout with the existing offline environment and sibling source worktrees, run python -B trajectory_v1.py check for synthetic checks. Then run first, second and score as separate invocations of the same script in that order. Use python -B -m pytest -q -p no:cacheprovider test_trajectory_v1.py for tests. The first stage creates runs/trajectory_v1 exclusively; each stage writes exclusively and seals its measurements before the next stage. Do not inspect intermediate measurements or adapt the design. Stop and document any failure before a technical amendment. Preserve all files. No model outputs, mappings or labels belong in Git.

