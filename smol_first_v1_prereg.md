# smol_first_v1 | First-sentence evaluation on SmolLM2

## Prospective scope

Branch research/smol_first_v1 and annotated tag prereg/smol_first_v1, parent 2b3fe84d93ae85e57e09341093cdaee83bcae0b6. Register before SmolLM2 diagnostic fitting or study inference. Only unrelated synthetic prompts were used for model checks. Tokenization of the fixed inputs is allowed. No evaluation-dependent model selection, pilot, parameter adjustment, exclusions, optional stopping, replacement checkpoint or panel expansion.

The earlier 1,440-candidate search and both first_v1 outcomes are known. Qwen2.5 showed a negative first-sentence edit effect and positive interaction. Qwen3.5 showed a positive unedited shortening effect. The remaining tests were inconclusive. No direction passed on both Qwen checkpoints. This follow-up tests transfer of the procedure to one non-Qwen checkpoint on the same items. It cannot isolate architecture from size, tokenizer, instruction tuning or edit geometry, establish generality across families, or supply a fresh sample of facts.

## Questions, decision rules and reporting

The primary endpoint is strict whole-displayed-answer correctness (ok). B and E denote unedited and edited. F and S denote full and first-sentence views of the same generation. One family of three two-sided tests, Holm adjusted at 0.05 across this new checkpoint only. Report all tests regardless of sign. Retain the original six Qwen decisions unchanged. No cross-model pooling or selection of the better comparator.

1. Primary question. E_S minus B_S tests benefit under a common first-sentence display. A significant positive result supports benefit on SmolLM2, a significant negative result supports harm and matches the Qwen2.5 direction.
2. B_S minus B_F tests standalone shortening. A significant positive result matches Qwen3.5.
3. (E_S minus B_S) minus (E_F minus B_F) tests the interaction. A significant positive result matches Qwen2.5 and means shortening improves the relative edit effect. The edit can still hurt.

Only call a specific previous result reproduced if its named comparison passes in the same direction. Name that checkpoint and disclose the other checkpoint's result alongside it. Opposite significant signs are directional conflicts. All other outcomes are inconclusive. A null establishes neither equivalence nor absence of a benefit. No omnibus success criterion, substitution of hypotheses, or mechanistic EOS claim.

Use inherited length_v1.summarize. Average paired contrasts within each of 144 facts across all three conditions, then weight facts equally. Form interactions before clustering. Use 50,000 two-sided fact sign flips with plus-one correction and 10,000 paired fact bootstrap draws for marginal 95% percentile intervals, seed 0. Assume independent clusters and sign symmetry under the null. Report raw and adjusted p-values and effects in percentage points. Intervals are not simultaneous. Report all four arms' counts, means, mean tokens, empty counts and condition accuracies. Report gains and losses for simple contrasts. Full edit effects, edited shortening, core analyses, core-minus-ok counts and subgroup patterns are descriptive. Any other tests are exploratory.

## Fixed sample, checkpoint and transfer

Use first_v1.panel unchanged, in original order. The 144 subjects comprise 36 each of country capitals, book authors, film directors and element atomic numbers. Each contributes supporting, insufficient and negated-distractor evidence, yielding 432 prompts. Preserve inherited exact-overlap, source and regeneration checks. See first_v1_prereg.md for fact provenance. The 84 original diagnose items from cross_v1.diagnose_inputs are separate from evaluation. Freeze all rendered token IDs, package versions and model fingerprint in smol_first_v1_inputs.json.

Use [HuggingFaceTB/SmolLM2-360M-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct/tree/a10cc1512eabd3dde888204e902eca88bddb4951), revision a10cc1512eabd3dde888204e902eca88bddb4951, fingerprint fe5f214635a19e4d. Selected for small size, non-Qwen Llama architecture with accessible MLP projections, and local FP32 feasibility. No remote code. Intel Arc 140V 16 GB, deterministic PyTorch FP32 eager XPU, one CPU thread. Use pipeline.build_prompt with native chat formatting, left padding ID 2, greedy rescue_v1.decode without a gate, batch 8 (last diagnostic batch 4), penalty 1.1, cap 128. Stop on chat end 2 or end-of-text 0 to mirror the two original stop markers. Padding is masked.

Transfer the original cross_v1 diagnostic procedure once. The model requires its own direction. Partition unedited diagnostic completions by GroundTruthChecker.check_v2 correct_behavior. This heuristic is for fitting only. For each completion concatenate prompt and generated content IDs, average the last up to 32 generated-token hidden states per layer, using zeros for empty content. Take normalized incorrect minus correct bucket means with pipeline.contrast_direction. Abort for either bucket below five, nonfinite direction or final gap at most 1e-8. Save diagnostic audit and direction locally. No tuning on test answers or manual bucket edits.

Preserve final-block placement, mapping zero-based 23 of 24 to 31 of 32. With the final hidden-state direction, take the 64 largest signed down-projection column dot products and subtract 8 times each projection along that direction via pipeline.apply_edit. Keep absolute k and alpha fixed despite different width. Verify alpha zero on toy inputs, changed weights, identical selected columns, finite decoding scores and exact restoration. Save selection and seal hashes. Any integrity failure halts the run. Preserve artifacts and document any needed amendment before retrying.

## Generation and blinded review

Generate 432 baseline and 432 edited outputs. Use first_v1.views and controls_v1.cuts unchanged to derive both full and first eligible sentence views from each sequence, retaining the full answer if no boundary qualifies. No text repair, length matching or fresh generation for short views. Retain empty and capped answers. Deduplicate the 1,728 views only for identical displayed text within item. Shuffle with SystemRandom. Keep mapping, diagnostic data, generations, seals and scores private. Export only the blank review sheet and first_v1_rubric.md.

Use the unchanged first_v1_rubric.md and collect both core and ok independently on every row. The prior blinded adjudication accepted explicit personal ignorance as an abstention on insufficient prompts. This history is disclosed for interpretation, without preassigning any new labels. Use two fresh independent reviewers without earlier ratings or project context. Prefer unexposed humans. If using AI, use isolated fresh sessions, record exposure and AI involvement and report AI assistance. Recommend independent human validation before submission. Do not reuse any existing decisions. Human adjudication must be blind to initial ratings and conditions. Show the full visible question, passage and answer for every dispute with no suggested ratings. Preserve all agreed fields. Record deviations before changing the procedure. Lock verified labels before scoring.

## Execution after publication

Use the pinned local cache and original XPU environment with HF_HUB_OFFLINE=1. Run python -B smol_first_v1.py with one command at a time. Run check, then generate, then export. Pause for review. Under runs/smol_first_v1 save review_a.csv and review_b.csv, run compare, preserve tiebreak.csv and fill a separate adjudicated.csv. Run lock before score. Keep the original checkout clean. All study outputs are exclusive writes.

Tests use python -B -m pytest -q -p no:cacheprovider test_smol_first_v1.py test_first_v1.py test_controls_v1.py. No prior Qwen generations, scores or labels are inputs.
