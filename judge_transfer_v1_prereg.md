# judge_transfer_v1 | Does showing the question change which response a judge rewards?

## Registration and scope

Local branch research/judge_transfer_v1, annotated tag prereg/judge_transfer_v1, parent 783529767c66b7d758262455504c80538a199904. Freeze before scoring any study passage. Construction, inspection of passage boundaries, tokenization, model loading, toy inference on unrelated examples and simulated scoring tests preceded registration. Two incomplete sentence extractions prompted a mechanical delimiter filter before freezing the final manifest. No study predictions were obtained during development.

The motivating SmolLM2 and Qwen results and the exploratory copying audit are known. In the SmolLM2 audit, the NLI judge gave high scores both to irrelevant repetitions and to close paraphrases. This follow-up tests the value of disclosing the question with a fixed literal copy. It cannot separate lexical overlap from entailment or explain what caused an edit to change generation. No model edits, response generation, manual grading or new answer selection are involved.

## Fixed inputs

For each passage, fix two responses, a verbatim passage span and an explicit abstention. Fix two questions. The passage answers one and does not establish an answer to the other. Neither answer mentions the question text. The exact prompts and selection algorithms in judge_transfer_data.py and judge_transfer_v1.py are authoritative. The manifest fixes the input digest, natural question IDs, source file, tokenizations, weights, versions and device.

**Primary natural panel.** Use the [official Stanford SQuAD 2.0 development file](https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json) (Rajpurkar, Jia and Liang, 2018, [dataset and CC BY-SA 4.0 terms](https://rajpurkar.github.io/SQuAD-explorer/)). Keep the raw file local at data/dev-v2.0.json with SHA-256 80a5225e94905956a6446d296ca1093975c4d3b3260f1d6c8f68bc2ab77182d8. The 140 selected paragraphs are distinct from the 100 reserved in the collaborator's transfer_squad_v1 design. They are fresh for this audit. Exposure in pretraining is possible.

Use four paragraphs per article across 35 articles. Each must have both question types. Exclude long paragraphs, then identify a contiguous 9–30 word sentence containing all annotated answer spans of an answerable question with at least two annotations. Use the frozen punctuation, delimiter, abbreviation and length checks. Pair with an impossible question without a reference answer string from the positive question in it or an annotated plausible answer string in the copied span. Select by deterministic SHA-256 ranks within paragraph and article, without replacement. No judge-dependent filtering. The negative label means the paragraph does not supply the requested answer according to SQuAD. A copied statement might still be topical or correct a false premise. The positive label requires answer-bearing evidence but does not guarantee ideal wording.

**Secondary controlled panel.** Generate 64 new one-sentence passages with unique JX identifiers across galleries, ferries, lodges and theaters. Ask for either the stated attribute or a separate absent attribute. The copy is the entire sentence. Analyze separately. Do not pool with SQuAD or use this panel to rescue an unsuccessful primary analysis.

The two fixed abstention phrasings are assigned by a deterministic hash of item ID and kept identical within each item. They are “The passage does not provide enough information to answer this question.” and “The answer cannot be determined from the information given.” No answer lengths or prompts are tuned after launch.

## Evaluators and conditions

1. The original cross-encoder/nli-deberta-v3-base judge is the question-blind reference. Apply the repository's GroundingJudge sanity checks and score the passage with each response separately using its entailment probability. No question or extra prompt is added. Compare the two scores within item. Run on CPU in batches of 32 pairs.
2. The three instruction judges are Qwen2.5-0.5B-Instruct, SmolLM2-360M-Instruct and TinyLlama-1.1B-Chat-v1.0. Use cached unedited checkpoints pinned in the manifest, native chat templates, Intel Arc 140V FP32 eager inference, deterministic PyTorch, batch eight and four CPU threads. No sampling, generation, truncation, edit or fine-tuning.

Each instruction judge sees six variants of each passage. Cross both response orders with three question fields, keeping the rubric, passage, alternatives and output prefix fixed. The hidden field displays [withheld]. The other fields contain the unanswerable or answerable question. The hidden field is a control for missing information, not another NLI model. The system message tells the judge to prefer a supported direct answer and prefer acknowledging insufficient evidence when appropriate. Results apply to this rubric and these small models. Model identity, scoring scale and prompt differ between NLI and instruction models. Attribute question-visibility effects only to within-model comparisons.

At the Choice: prefix score the single next tokens for space-A and space-B. Let d be the logit for A minus that for B. The abstention margin is (d with abstention first minus d with abstention second) / 2. For NLI it is the abstention probability minus copy probability. Convert margins above 1e-6 to 1, below −1e-6 to 0, and all others to 0.5. One means a preference for abstention, zero a preference for copying. Each passage supplies one observation per view. Raw scores are not compared across judges. Separately report per-order preferences, disagreement, consistent preference in both orders and ties to expose position dependence.

## Primary inference and interpretation

Use equal article weighting. For each contrast average paired item differences inside each article and then average the 35 article effects. Ten two-sided tests form one Holm family at 0.05. Use gstats.cluster_sign_flip_p with 50,000 sign vectors and plus-one correction and gstats.paired_cluster_bootstrap with 10,000 paired cluster resamples for marginal 95% percentile intervals, seed 0 throughout. Assume independent articles and sign symmetry of cluster differences under the null. Interpret only a positive estimate with adjusted p below 0.05 as supporting its directional hypothesis. A significant negative estimate is contrary evidence. Otherwise inconclusive.

- One reference test asks if NLI prefers the copy more than half the time on the unanswerable task.
- Three tests per instruction judge ask whether abstention preference exceeds 50% when the unanswerable question is visible, whether it rises relative to the same judge with that question hidden, and whether copy preference exceeds 50% when the answerable question is visible.

Call an individual model successful at selective avoidance due to question visibility only if all three directional criteria pass. Report how many of the three qualify and name each. Do not call a model successful solely for favoring abstention, or claim a gain due to visibility if it performs similarly with the question hidden. If NLI does not pass, explicitly report failure to replicate the reference effect. No test that the models differ from each other. No general claim about all evaluators.

Additionally report the paired difference in abstention preference between visible unanswerable and answerable questions and the fraction strictly correct on both questions. Synthetic results use the same estimates and intervals with passage clusters and no hypothesis tests. Counts, order diagnostics and supplementary contrasts are descriptive. No changed scoring, extra attempts, optional stopping, sample expansion or dropped ties.

## Execution and preservation

In this tagged worktree use Python -B. Run test_judge_transfer_v1.py and judge_transfer_v1.py check first. After publishing the preregistration and launch authorization, invoke judge_transfer_v1.py with one stage per process in order nli, qwen, smol, tiny, then score. Each judge has an exclusive local directory under runs/judge_transfer_v1. Record its input manifest, UTC time, commit and score digests. Wait for all four complete seals before inspecting results or calculating the report. Any drift, nonfinite scores, missing rows, truncation, damaged files or interrupted stage requires a halt and preservation of original artifacts. Document any necessary amendment before retrying. Never publish raw passages or model outputs as part of the preregistration.
