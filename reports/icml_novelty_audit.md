# Literature and novelty audit for the grounding-edit experiments

## Decision

Continue as an empirical study of how a weight edit changes when an answer ends. The strongest candidate contribution is a diagnostic intervention paired with two controls. A broad claim that early stopping improves factuality would duplicate prior work. The search did not identify a paper combining this specific stop-decision transfer with both exact length-reallocation controls after a grounding edit. This is a bounded search result, not a priority guarantee.

## What the intervention isolates

The [registered decoder](https://github.com/maanyachugh17/grounding-audit/blob/d9b0ed6a9203b7d3d82e15517d6a33ae1ae6eddf/rescue_v1.py) evaluates both models on the same running prefix. If the unedited model would terminate under the decoding rule, stop. Otherwise emit the edited model's highest-scoring nonterminal token, even if the edit would have stopped. The baseline never supplies answer words. The two forward passes make this a diagnostic with substantial inference cost. The procedure can still change subsequent content by changing how long generation runs.

The [control protocol](https://github.com/maanyachugh17/grounding-audit/blob/d9b0ed6a9203b7d3d82e15517d6a33ae1ae6eddf/cross_match_v1_prereg.md) preserves the complete rescue-length histogram within evidence type. The secondary policy additionally fixes exactly which prompts get shortened. The feasible assignments are constrained by each edited answer's available tokens. The study computes expected correctness over all feasible cuts and uses joint allocations to measure how often a random policy matches rescue. This tests allocation of lengths, not a unique internal circuit.

## Nearest prior work and the boundary of each claim

| Work | Prior contribution | Implication for this project |
|---|---|---|
| [Know When To Stop](https://arxiv.org/abs/2404.05411) | Measures factual drift in biographies and evaluates early stopping and reranking. | The observation that a good beginning can acquire errors later is established. Focus on how an edit changes that behavior under passage-only scoring. |
| [Less is More](https://arxiv.org/abs/2402.14545) | Connects multimodal hallucinations to EOS decisions and alters supervision to improve stopping. | An EOS explanation for hallucination is established. Our intervention operates at decoding time on a specific pair of models. |
| [Say Less, Hallucinate Less?](https://arxiv.org/pdf/2611.23179) | Section 2 varies a constant EOS bias under greedy decoding, reconstructs stopping curves from shared prefixes, and tests how much of a preference-optimized model's apparent improvement follows from stopping or changing coverage. | Closest evaluation precedent. They vary the EOS threshold within a model. We consult another checkpoint on each actual prefix. A tuned constant-bias baseline is essential to measuring the added value of doing that. |
| [LeHaCE](https://papers.neurips.cc/paper_files/paper/2024/file/c9b551a2e195a209fc0b280de2f7f781-Paper-Conference.pdf) | Investigates object hallucination comparisons at controlled description lengths. | Length control itself is established. Explain what the exact feasible assignment and fixed-subset comparisons identify. |
| [When EOS Tokens Disagree](https://arxiv.org/abs/2609.20511) | Shows how teacher and student termination-token preferences can differ during distillation, and examines treating equivalent tokens jointly. | Distinguish raw summed EOS probability from the penalized greedy decision. Report termination IDs and decision disagreements per checkpoint. |
| [Long-form evaluation of model editing](https://arxiv.org/abs/2402.09394) | Finds limited agreement between short-completion metrics and extended generation after edits. | Evaluating an edit beyond short answers is established. Our design separates one decoding decision and tests whether changing it recovers correctness. |
| [Nullu](https://arxiv.org/abs/2412.13817) | Uses a contrastive hallucination subspace to change vision-language model weights. | Projection-based hallucination editing has precedents. The selected sparse, amplified edit is a case study. |
| [ContextFocus](https://arxiv.org/abs/2601.04131) | Steers activations toward contextual evidence under conflicts with memorized knowledge. | Contextual steering is established. Test a published steering method before claiming the effect generalizes across interventions. |

**Provisional near-neighbor.** A [public submission summary](https://acceptodds.com/papers/iclr2027-53461) for *From Hallucinated Targets to Runaway Repetition* describes matched-prefix tests and an intervention on structured list closure after changing supervision. Treat this as a warning against claiming the first matched-prefix stopping diagnosis. Verify the primary manuscript before citing it as evidence. List closure in relation extraction differs from transferring an unedited model's EOS decisions in passage QA.

## What the current evidence supports

| Finding | Qwen2.5-0.5B | Qwen3.5-0.8B |
|---|---:|---:|
| Raw EOS change after a fixed correct rejection | −51.15 pp | +1.86 pp |
| Rescue versus edited, original 432-prompt studies | +3.01 pp | +3.47 pp |
| Rescue versus generic matched cuts, fresh reviews | +11.12 pp | +6.26 pp |
| Rescue versus cuts on the same shortened prompts, secondary | +3.54 pp | +2.69 pp |

The joint replication failed. A decrease on that particular fixed rejection probe did not accompany both rescue benefits. The data cannot establish universal EOS suppression, complete mediation, or why the specific per-prompt decisions differ. The new controls use 432 and 429 prompts respectively. Three Qwen3.5 forced continuations could not be matched by shortening.

On Qwen3.5, preserving correct supported answers accounted for about 23.24 of 26.85 expected net gains over generic cuts. On insufficient evidence, generic cuts achieved 72.98% versus 73.61% for rescue. Random cutting can damage complete answers. The secondary comparison limits selection effects but retains that weakness. The 10,860 blinded rows are repeated views of 429 prompts, not independent test examples. The reference tails describe allocations on this benchmark.

## Priority experiments

1. **Test the need for the unedited model.** Freeze a constant EOS bias on separate development facts to approximate rescue length. Evaluate on fresh facts with no outcome-based retuning. Include unedited, edited, transferred stopping, and biased edited decoding. Report length mismatch, accuracy, answer coverage, and inference cost. A bias that matches accuracy at comparable length would weaken the practical case for a second model.
2. **Test completeness.** Add a predefined sentence-boundary policy with explicit treatment of one-sentence outputs, incomplete final clauses, and abbreviations. Report feasibility and residual length imbalance. Do not claim exact matching if boundary restrictions prevent it.
3. **Test generality.** Include a non-Qwen family and an established context-steering intervention, with a preregistered construction rule and no selection on the new outcomes. Use new facts and realistic passages. Preserve all failures.
4. **Audit labels.** Separate correct answer content, unsupported additions, and incomplete answers. Get independent blind human judgments on a preselected sample with attention to disputed cutoffs. Preserve the already locked analyses, disclose AI-assisted adjudication, and report sensitivity separately.

## Suggested positioning

We investigate whether changes in termination decisions contribute to degraded passage-grounded answers after a selected weight edit. We let the unedited checkpoint decide when to stop while retaining the edited checkpoint's choice of content tokens. Across two Qwen checkpoints, this intervention improved reviewed correctness and outperformed feasible random cuts matched on response-length distributions. Its benefit persisted even though the direction of the EOS change on a fixed rejection probe reversed across checkpoints.

## Search scope

Targeted web and arXiv full-text searches included ACL Anthology, NeurIPS proceedings and OpenReview-indexed material. Query families covered semantic drift and factuality, EOS suppression and logit bias, teacher/student termination mismatch, reference-model stop overrides, length-matched truncation, context steering, weight projection, and long-form editing failures. Evidence screening used abstracts and selected methods sections. This was not a systematic review of every paper or source repository. A differently named implementation or recent unindexed manuscript could overlap.
