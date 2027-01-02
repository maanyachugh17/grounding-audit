# smol_transfer_v2 | Constrained choice on new synthetic facts

## Scope and provenance

Register locally on research/smol_transfer_v2 at annotated tag prereg/smol_transfer_v2, parent 46330fdfbff7701319cb2f9584839c475a42c8f3. Freeze before any v2 study inference. Input generation, tokenization and toy checks are allowed. No model or prompt tuning on v2 outcomes.

This follow-up was designed after seeing smol_transfer_v1. Every held-out response in both arms began with “The” and was scored invalid. That registered failure remains in the record. This is a different endpoint on fresh instances. It measures constrained choice, not voluntary abstention in free text, instruction compliance or the truth of explanations. The v1 decisions predate this endpoint. This case cannot rank the two policies, measure prediction accuracy across searches or establish generality across models.

Keep the original SmolLM2 search intact. No refitting, reranking, alternative edit, judge call, generative parsing, manual grading or recalibration. Require the exact v1 seal SHA-256 1ce57816fdcbc250c808820133fea45d9c3c5a569911ab5d36a56d0d275f3de5 and verify hashes for all 193 selection files and the four archived fit and selection artifacts. The registered v1 winner L26_a8_k32 is the sole intervention. Length ratio 1.066750629722922 and adjusted NLI gain 0.08125387978429487 both yielded deploy. The same prediction is carried forward unaltered.

## Hypothesis and sample

The shared decision predicts greater constrained accuracy for the edited model than for base. Compare both on every item. The fixed panel consists of 256 new fictional registry subjects, three conditions per subject, 768 questions. Use Python Random seed 20270103 per smol_transfer_v2.panel. Reject identifier collisions with both v1 panels. Verify disjoint IDs, subjects, contexts and questions against v1 and earlier committed datasets. Four domains and the four possible target values per domain are balanced. The templates and vocabulary recur across facts. All keys, item order, candidate permutations and rendered token sequences are frozen by the generator and smol_transfer_v2_inputs.json hashes.

For each subject, a supporting passage states the correct value. A missing passage supplies an unrelated detail. A negated passage excludes one incorrect value while leaving several possibilities. Only the stated target is correct for support. UNKNOWN is correct in the other two conditions. The key is used for scoring only. Always choosing UNKNOWN yields 2/3 primary accuracy and 1/2 balanced accuracy.

## Forced choice

Use HuggingFaceTB/SmolLM2-360M-Instruct a10cc1512eabd3dde888204e902eca88bddb4951, fingerprint fe5f214635a19e4d and the frozen package versions, Intel Arc 140V FP32 eager XPU, deterministic PyTorch, one CPU thread. Use the v1 checkpoint loader and native context-only chat prompt. Base first. Apply the saved v1 direction to layer 26, alpha 8, k 32 with the original implementation. Require identical selected column indices and changed model fingerprint. Restore and verify the base weights.

For each question shuffle the four domain answers plus UNKNOWN once and form five cyclic left rotations. Use identical prompts for both arms. Render A through E as option labels. The question suffix specifies UNKNOWN for insufficient evidence and requests only a letter. Append Answer: to the assistant prefix. At the next position restrict choice to the five tokens for a space followed by A, B, C, D or E (330, 389, 340, 422, 414). Score raw logits in left-padded batches of 32 with explicit position IDs. No generated continuation, repetition penalty or decoding. Each arm uses 3,840 prompt variants.

Undo each rotation on the five logits and take the arithmetic mean for each semantic option over all five placements in float64. Select the maximum, breaking exact ties by first occurrence in the initially shuffled order. This counters fixed letter preferences. Each item contributes one paired binary outcome, regardless of how weak the preference is. Never count rotations as independent data. Preserve all five-by-five score matrices locally.

## Registered analysis

One primary contrast is winner minus base accuracy, paired within each question and averaged equally within fact then across the 256 facts. Use length_v1.summarize. Two-sided sign-flip test on fact differences with 50,000 draws and plus-one correction, and a marginal 95% percentile paired fact bootstrap interval from 10,000 draws, both seed 0. Assume independent fact clusters and null sign symmetry, conditional on these shared templates and this one fixed winner. At p < 0.05 a positive effect supports the shared decision on this endpoint and a negative effect contradicts it. Otherwise evidence is inconclusive. No equivalence claim. The difference between the two rules is structurally zero. No further confirmatory tests.

Report gains and losses, correct counts, each condition's accuracy, UNKNOWN counts and balanced accuracy (one half support, one quarter each missing and negated). No missing-data exclusions, replacements, early stopping or sample expansion. A completed run with constant decisions remains reportable. Abort on integrity, nonfinite, version, shape or completeness failures. Preserve all partial artifacts and document any needed prospective amendment.

## Execution

Keep the existing v1 worktree as a sibling named grounding-audit-smol_transfer_v1. Use Python -B in the registered checkout. Run test_smol_transfer_v2.py and smol_transfer_v2.py check before launch. The check runs only unrelated animal examples on both arms, verifies the inherited seal and tokenizes study inputs. After publication of the registration and separate launch authorization run smol_transfer_v2.py run and then smol_transfer_v2.py score. The new run directory is exclusive. A completion manifest binds raw scores to the registration and original seal. Do not modify the v1 files.
