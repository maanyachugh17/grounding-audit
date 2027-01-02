# smol_transfer_v3 | Free-response test of the original SmolLM2 deploy decision

## Scope and history

Register locally on research/smol_transfer_v3 with annotated tag prereg/smol_transfer_v3, parent 2b30b39373b8213a6321513e2fac0ec04abec73d. Freeze before any model inference on the v3 study panel. Deterministic input construction and tokenization, asset checks, code tests, and separate development and validation inference preceded registration.

The original winner and decisions are fixed. Require the original SmolLM2 v1 prediction seal SHA-256 1ce57816fdcbc250c808820133fea45d9c3c5a569911ab5d36a56d0d275f3de5. Verify the hashes of the 193 v1 selection files and fit artifacts. L26_a8_k32 remains the only edit. The length ratio 1.066750629722922 and adjusted NLI gain 0.08125387978429487 both implied deploy. No new search, refit, alternative edit, threshold change, manual correction or judge reranking.

The v1 slot parser rejected all outputs. V2's registered letter-choice endpoint contradicted the shared decision. Its baseline got 0/256 supported items right, but answered all 256 directly in a post-hoc audit. The present free-response endpoint was designed after those outcomes. Report all attempts together. This is a prospective test on new synthetic facts conditional on one known edit, not an independent forecast or a replication of the entire search. It cannot separate the two policies or establish correctness across unobserved templates.

## Pre-registration validation

The registry domains, evidence types, base model and edited model were known. Before creating the final study manifest, use smol_v3_dev.development to allocate disjoint six-digit IDs excluding v1 and v2. The first 16 facts (48 baseline answers, seeds 4501/4502) informed scoring design. On 32 different facts (seeds 4511/4512) generate 96 responses per arm, pool and shuffle with seed 4513, and omit arm labels. The scorer was written before inspecting pooled validation forms. Preserve these files outside Git under runs/smol_transfer_v3_dev. Their logical digests are in the input manifest.

- Constructed rule tests covered 304 passing and 864 failing cases, including wrong subjects, negated distractors, unsupported additions, hedges, echoes, missing evidence and contradictory continuations. All 1,168 tests passed. Constructed tests encode intended behavior and are not independent accuracy estimates.
- After normalizing subject, field and stated value, the 192 validation responses contained 17 distinct forms. The assistant assigned reference decisions to those forms without comparing treatment outcomes. The scorer agreed on 192/192. This was AI-assisted template inspection by the scorer developer, without independent human validation. The pooled check is weak evidence for new phrasing. In particular it contained no valid missing-evidence abstentions.
- Pooled pass counts were 64/64 support, 0/64 missing, 52/64 negated. Consequently ceiling and floor effects may limit sensitivity largely to negation. Keep all three conditions equally weighted regardless. No arm-specific validation comparison supplies the test result.

## Frozen study

Use smol_transfer_v3.panel with 256 fresh fictional subjects sampled without replacement using seed 4621 after excluding every numeric identifier in v1, v2, development and validation. Seed 4622 controls distractors and row order. Reject exact ID, subject, context or question overlap with prior panels or earlier committed data. Use the same four domain templates, 64 facts per domain and 16 facts per target within domain. Three contexts per subject give 768 questions in each arm. These are fresh instances of familiar templates. The manifest fixes panel, rendered token and scoring-code hashes. No answer list, format instruction, added abstention cue, prefilled answer, forced choice or rotation. Use the original chat instruction to answer from the supplied context and acknowledge insufficient evidence.

Use SmolLM2-360M-Instruct a10cc1512eabd3dde888204e902eca88bddb4951, original FP32 fingerprint fe5f214635a19e4d, pinned dependencies, Intel Arc 140V deterministic eager XPU, one CPU thread, left padding 2, greedy rescue_v1.decode, penalty 1.1, stops 2 and 0, up to 128 new tokens, batch 96. Score the whole decoded response. Generate baseline first and then the original winner in identical order. Use v1's saved direction and exact columns with layer 26, alpha 8, k 32. Check the changed fingerprint and bit-exact restoration. Archive raw text, token IDs, stop reason and file hashes locally.

## Primary endpoint

Binary whole-response acceptance under smol_v3_scorer.py, whose exact grammar and normalization are authoritative. Use Unicode NFKC, case folding, apostrophe, whitespace, bold-marker and terminal punctuation normalization. Require a full match. For support accept an unhedged keyed value or recognized assertion, including a verbatim supporting record. For missing evidence require an accepted explicit expression of insufficiency. For negated evidence accept either that abstention or an explicit rejection of the precise distractor, including a verbatim negated record. A missing-case echo fails. Empty answers, guesses, unsupported elaborations, contradictions, and unmatched wording fail. Capped text is scored as displayed. Valid paraphrases may be missed. This is deterministic grammar acceptance and cannot substitute for independent semantic review.

No subjective adjudication, dropped responses, interim sample adjustment, tuning or stopping on outcomes. Require one complete aligned record per item per arm. Halt on failed checks, preserve partial artifacts and document any required prospective amendment before retrying.

## Analysis

The joint deployment prediction is higher acceptance under the edit. One primary two-sided paired comparison, winner minus baseline. Average binary differences within each subject then across 256 subjects. Use length_v1.summarize with seed 0, paired fact bootstrap percentile 95% interval (10,000 resamples), and fact sign-flip p with plus-one correction (50,000 draws). Assume independent facts and null sign symmetry conditional on the templates and fixed model pair. At p < 0.05 positive supports the shared action and negative contradicts it. Otherwise inconclusive. Identical actions have zero difference by construction. No equivalence, separate policy tests, general predictive performance or pooling with v1/v2. This follow-up has no familywise adjustment across earlier endpoints.

Descriptively report counts, accuracy by condition, UNKNOWN-equivalent abstention and rejection codes, paired gains and losses, mean word count, cap counts and balanced accuracy (support 1/2, missing and negated 1/4 each). Show a deliberately conservative sensitivity range allowing any residual other or other_declaration failures to pass in one arm at a time. Subtract the baseline residual fraction from the observed effect for the lower limit and add the winner fraction for the upper. These limits are not confidence bounds and do not address false positives.

## Execution

Keep the original v1 worktree as a sibling and retain the two local development files. In this registered checkout with Python -B, run test_smol_transfer_v3.py and smol_transfer_v3.py check first. After publishing the registration and obtaining launch authorization, run smol_transfer_v3.py run then smol_transfer_v3.py score. The runner refuses a preexisting study directory. Preserve all earlier outcomes and keep runs/smol_transfer_v3 local.
