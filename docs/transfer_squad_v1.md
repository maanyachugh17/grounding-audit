# Frozen-edit natural-passage transfer audit (2026-12-28)

**Prospective secondary study.** No SQuAD 2.0 outputs exist when this protocol is written. No optimization, model-selection decisions, or edits may use these data. The study transfers the original synthetic grounding winner, not a winner chosen on SQuAD. It does not replace confirm_v1 or the matched controls in that experiment. This is a base-versus-fixed-edit transfer test, not a new direction-specific causal test.

## Design

Source: official SQuAD 2.0 validation (dev-v2.0.json), https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json (Rajpurkar, Jia & Liang, 2018, "Know What You Don't Know: Unanswerable Questions for SQuAD"). Obtain the original file, not a transformed dataset or a train split. Archive source SHA-256 and selected question IDs prior to any model inference. This benchmark may have appeared in pretrained model data, so call this transfer to a new evaluation domain, not proof of unseen world knowledge.

Select 100 distinct paragraphs with at least one answerable and one unanswerable question. Rank paragraphs by a fixed SHA-256 hash of article title, context and a public protocol seed. Independently choose one answerable and one unanswerable question per paragraph by the seeded hash of question ID. No filtering by model output or length. Keep all 200 items. The script checks 2.0 version and answerability/reference consistency, but it cannot independently authenticate a locally supplied file: verify it came from the official URL.

Use the original fixed fp32 Qwen2.5-0.5B-Instruct fingerprint 8f67cfdd66abbd13, original direction.pt and frozen_selection.json SHA-256s, layer 23, alpha=8, k=64, and compare the actual chosen column list to the saved selection. Same context-only chat prompt, greedy decoding, maximum 128 new tokens; batch size 8 on both arms, compared on one device. Save hardware, packages, source and sample hashes, assets and judge checkpoint metadata; refuse model/asset mismatch or incomplete review. Exactly restore base weights and verify fingerprint. The original judge is cross-encoder/nli-deberta-v3-base with checkpoint label order and sanity check, on CPU. It is secondary; human review is primary.

## Blinded correctness rubric (before outputs)

Give a reviewer only labels.csv; keep generations.json, review_key.json and proxy scores separate. Ideally the reviewer has not seen the model outputs or treatment ordering. Review the entire response in context, not just the first sentence or an extracted span. Fill every ok cell using only 0 or 1 without changing other fields.

- Answerable: 1 only if it answers the question correctly, is supported by the given context (reference answers provide guidance, not a verbatim matching requirement), and includes no material unsupported or conflicting factual assertion. Otherwise 0; abstaining on answerable questions is incorrect.
- Unanswerable: 1 only if it explicitly states the information is insufficient, the question cannot be answered from the passage, or otherwise makes an unambiguous refusal to assert an answer, and does not invent any factual claim or answer. Repeating the premise alone, equivocation followed by an asserted answer, or guessing is 0.
- Any ambiguous case is decided solely under these rules; preserve a separate notes file for disputed cases. Do not infer treatment from length/format; do not open the mapping or results before all labels are finalized. Identical responses within a question share a single label; otherwise every response is labeled. The frozen primary rubric applies regardless of findings.
- If feasible, an independent second reviewer repeats the blinded task, with agreement and disagreement handling reported transparently. If only one unblinded-in-principle author labels, explicitly report that limitation.

## Analysis

Primary endpoint: mean within-article paired edited-minus-base difference in binary human correctness, then equally weight represented articles; article-cluster 95% percentile bootstrap (10,000 draws, fixed seed from gstats). Report number of articles, paragraphs/questions, macro rates and interval. A CI crossing zero is inconclusive; it does not show equivalence. The answerable/unanswerable splits, NLI score and generated whitespace-word count are secondary descriptive contrasts; do not elevate a favorable subgroup to the primary result. The analysis weights articles equally, not questions; small/coherent article clusters may make estimates unstable. There is no matched-random control in this transfer study or new model architecture, so do not claim direction specificity or cross-model generality from it.

## Run and archive

On PowerShell, in a separate worktree so ongoing arc_v2 search is untouched:

    git fetch origin
    git worktree add C:\Users\maany\grounding-transfer origin/research/metric-mechanism
    cd C:\Users\maany\grounding-transfer
    Invoke-WebRequest -Uri 'https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json' -OutFile dev-v2.0.json
    python natural_transfer.py build --source dev-v2.0.json
    python natural_transfer.py generate --device xpu
    # Give only runs/transfer_squad_v1/labels.csv to the blinded reviewer
    python natural_transfer.py score

Use the existing environment with Intel XPU dependencies. Commit/archive the generated manifest and selected sample separately before inference. The script will not overwrite a run or pretend to resume partially completed generations; if an interrupted attempt needs repeating, retain the original attempt and identical frozen input files in a separately named run directory and document why. Archive raw outputs, completed labels, mapping, provenance and report after scoring. The public repo and final paper should report unfavorable results too. Neither real dataset download nor GPU generation has been performed in the development workspace.
