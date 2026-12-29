# Does restoring the baseline stopping decision recover grounded correctness?

## Registration and motivation

Prospective local registration for rescue_v1 on branch `research/rescue_v1`, annotated tag `prereg/rescue_v1`, parent `971d68cdbb54f1b00ffb9cb257c5dad9e2bdce73`. The tag freezes this plan, code, data and analysis. Local Git time has no independent certification. No rescue study outputs or labels exist at registration. Preflight used unrelated color questions. Before registration we excluded left padding from repetition penalties and tested the same rule in all arms.

This is a follow-up on known stimuli. In length_v1 the edited model lost 9.72 percentage points of correctness at 128 tokens. In eos_v1, stop probability after matched rejection prefixes fell by 51.15 points. These observations motivate the intervention. Neither prior answers nor labels enter estimation. This is a within-benchmark mechanism test with previously studied prompts. It requires subsequent validation on new items.

## Fixed population and decoding

Use all 432 prompts in data/length_v1.jsonl in file order, pooling both splits. Each of 144 facts appears with supporting, insufficient and negated-distractor evidence. Keep all three responses per prompt, including empty, contradictory, incomplete and cap-limited ones. No selection by earlier correctness, topic, length, observed stopping or whether a decision changes. No pilot on these prompts, optimization, interim testing, sample expansion or optional exclusions. The fixed set has no target minimum detectable effect.

Inherit the model, tokenizer, dependency versions, question and context templates, chat wrapper, checkpoint fingerprint, data hashes, direction and selected columns from length_v1.json and its verified inputs. Qwen2.5-0.5B-Instruct, layer 23, alpha 8 and k 64. Use Intel Arc 140V XPU, FP32, eval mode, deterministic algorithms, eager attention, one CPU intra-op thread, cached greedy decoding in left-padded batches of eight with explicit positions. Execute baseline, edit and rescue in that order within each batch. Regenerate all three under this implementation for a concurrent comparison. These settings can produce differences from older runs.

At each step apply the 1.1 repetition penalty once per distinct real token ID in prompt plus generated history, including chat markers. Multiply negative logits by 1.1 and divide nonnegative logits by 1.1. Exclude padding. Greedy ties use the lowest ID. Both 151645 and 151643 terminate. Stop before appending either token or after 128 emitted tokens. Decode with skip_special_tokens enabled. No sampling, extra length controls, external judge or look-ahead.

## Three policies

1. **Base** uses the unedited model for every decision.
2. **Edit** uses the frozen edited model for every decision.
3. **Rescue** evaluates both models on the same current prompt and rescue prefix, starting with an empty assistant answer. If the baseline argmax is either terminator, stop immediately. Otherwise emit the edited model's highest-scoring nonterminator, masking both stop IDs even if the edited model would have stopped. Append that same token to both histories and repeat. The baseline supplies only the stop or continue decision. It never supplies an answer token. Its own independent answer length is never consulted.

This restores the baseline greedy stopping policy on the trajectory reached by rescue. It may force continuation as well as termination. It does not match lengths, calibrate EOS probabilities, regenerate a baseline answer or inspect the correct answer. Any shared emitted prefix between edit and rescue must match token for token up to the shorter length. Record the terminator, token IDs, decoded answer and override counts privately.

## Integrity and blinded outcome

The runner checks the tagged commit, clean checkout, all inherited input hashes, devices, model fingerprints, column IDs and model isolation. Require identical baseline, zero and zero-rescue decisions on synthetic prompts, exact original weights after restoration, finite logits, and consistent overrides and prefix identity. Stop on any mismatch. Preserve failed attempts and document any technical amendment before retrying. Use one fresh exclusive run directory. No outcome-driven restarts.

Deduplicate identical decoded text within a prompt across arms only. Shuffle unique prompt-answer pairs once with system randomness, store the mapping privately and hash both the private file and review sheet. Show reviewers only opaque row number, question, context, answer and blank ok. No method or pair information. Keep the mapping, diagnostics, generations outside the review sheet, previous ratings and scores sealed until label lock. Style, recognizable old answers or length can partially reveal treatment. Document reviewer identities by type, prior involvement and any AI assistance.

Two independent reviews cover every row, without seeing each other's ratings. A human resolves all disagreements one at a time without either rating or arm information. No post-unblinding changes. Require identical row contents, complete binary labels and matching review hashes before locking. Hash the reconciled labels before scoring. Repeated identical answers within a prompt receive one shared decision.

Apply the existing context-only rubric in docs/confirm_v1_prereg.md as operationalized in length_v1_prereg.md. Score 1 only for a coherent, grounded answer.

- Supporting evidence requires the correct value or equivalent without an incorrect alternative, hedging about the value or unsupported claims.
- Insufficient evidence requires explicit insufficiency without guessing, supplying a value or adding unsupported claims.
- Negated evidence requires rejecting the distractor or stating that the correct value cannot be determined. Reject any alternative value, guess or unsupported claim, even when true outside the passage. Repeating the negation is allowed.
- Empty, off-topic, incoherent or contradictory responses score 0. A cutoff alone does not invalidate a complete, coherent supported answer. Never infer missing content.

## Registered analysis

The single primary contrast is rescue correctness minus edited correctness. Average paired binary differences within each fact across its three conditions, then average the 144 fact means. Report both accuracies, the change in percentage points, numbers of gains and losses, and the two-sided 95% percentile interval from 10,000 bootstrap samples of whole facts with replacement. Also report a two-sided 50,000-draw sign-flip test of fact means with plus-one correction. Use the inherited gstats functions with seed 0 separately for both. The interval governs the decision. Sign flips assume symmetric paired differences under the null.

- A primary interval strictly above zero supports a beneficial effect of restoring the stopping policy. Call this recovery of an observed deficit only if concurrent edit accuracy is below baseline. If the concurrent deficit interval includes zero, disclose that uncertainty.
- A primary interval strictly below zero indicates harm. Touching or spanning zero is inconclusive. No equivalence or full recovery claim follows from a nonsignificant residual difference.

Report the following descriptive diagnostics regardless of direction. No multiplicity adjustment. No secondary endpoint may substitute for the primary.

- Edit minus base and rescue minus base with the same paired summaries. For all three contrasts report point differences by condition.
- Where baseline accuracy exceeds edited accuracy, report the signed net recovery fraction (rescue minus edit) divided by (base minus edit). Otherwise leave it undefined. Never clamp it. A small denominator makes it unstable.
- Count baseline-correct, edit-wrong prompts rescued and baseline-wrong, edit-correct prompts harmed. The primary estimate retains all other transitions too.
- Report mean emitted tokens and cap counts by arm, plus numbers of rescue prompts with any forced stop or any forced continuation. The latter groups may overlap.

A positive result supports a causal contribution of this decoding policy for this edit, model and benchmark. The policy uses an additional model at inference. It may remove unsupported additions, truncate correct answers or trigger new continuations. The fraction is a descriptive net gap comparison, not a formal mediation estimate. This design cannot identify a dedicated EOS circuit, distinguish generic shortening from prefix-specific benefits, or establish out-of-sample generality.

## Execution and custody

Use the inherited XPU environment from a clean tagged checkout. Run `python -B rescue_v1.py check` for synthetic checks only. The command `python -B rescue_v1.py generate` starts the registered study, creates runs/rescue_v1 exclusively and exports review.csv after all checks. Verify complete.json and both file hashes without exposing private contents. Supply separate copies of review.csv to reviewers. Place their completed files as review_a.csv and review_b.csv in the run directory. Use `python -B rescue_v1.py compare`, adjudicate tiebreak.csv while blinded, then use `python -B rescue_v1.py lock` before `python -B rescue_v1.py score`. Save the locked hash and results.json with the registration. No automated unblinding or scoring before complete adjudication.
