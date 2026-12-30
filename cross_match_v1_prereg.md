# Does baseline stopping beat generic shortening on Qwen3.5-0.8B?

Local prospective registration on research/cross_match_v1, tag prereg/cross_match_v1, parent 4c68ffc431b9316d87a434bb92f427a89239fd0d. No independent timestamp yet. No new control cuts or scores before registration.

The cross_v1 results and original match_v1 advantage are known. On 432 prompts the Qwen3.5 edit scored 274 and rescue 289. Rejection EOS suppression failed to replicate. This follow-up tests shortening only on reused facts. It cannot change that joint decision.

Keep all 429 prompts without forced continuation in source order (143 supporting, 144 insufficient, 142 contradicting). The three extensions cannot be reproduced by cutting edited text. Exclude them from both arms before matching. No other exclusions or interim analyses. Report the restricted denominator and avoid extrapolation to extensions. No prior labels enter the analysis.

Use the stored edited and rescued token IDs from cross_v1/private.json, SHA-256 `0a0b23c0ff7aa61d4f6b6dd798d9994bcb9d9e2abc9fceb68326d4875d6abbd7`. Verify the source registration, original inputs, original decoder, versions, exact prefix identity and absence of forced continuation among retained prompts. Use the frozen Qwen3.5-0.8B revision and L23_a8_k64 outputs described in cross_v1_prereg.md. No further inference, sampling of language outputs, changed weights or additional training. Keep the inherited 128-token cap. Decode the first k emitted token IDs with skip_special_tokens enabled. Keep empty strings, broken words and mid-sentence endings as displayed, with no repair or punctuation adjustments.

## Policies

Let E_i be the original edited token count and R_i the rescue token count for item i. All R_i are at most E_i. Assigning each answer its own R_i reproduces rescue exactly, so the comparison must reallocate lengths between answers.

**Primary generic shortening.** Within each of the three evidence conditions independently, draw uniformly from all permutations of that condition's retained rescue lengths satisfying 0 ≤ k_i ≤ E_i. Keep self-assignments, duplicates and forced matches. This fixes the entire histogram, total and mean of displayed token lengths within condition in every draw. The assignment uses only evidence type, edited lengths and the pooled rescue lengths. It never scores text, examines punctuation, consults a model or uses correctness. The number of shortened items may vary. This is an offline comparator with access to final edited lengths and a known target histogram.

**Secondary comparison conditional on which items were shortened.** Hold every unchanged item fixed at E_i. Within each condition reallocate only the shortened items' rescue lengths, uniformly subject to k_i < E_i. This preserves the exact 112-item intervention set and the length histogram. Include all 429 items in the denominator. This diagnostic asks whether cut placement helps given baseline selection of items. It is not an independent generic policy.

For both controls process length slots in descending order. For a slot of length k choose uniformly among unassigned recipients with enough tokens, using strict inequality in the secondary pool. Eligibility sets only expand as k falls. At zero-based slot j the number available equals the eligible pool size m minus j, regardless of earlier choices. The product of the inverse pool sizes is constant across feasible assignments. Duplicate budgets induce equal multiplicities. Feasibility follows from the observed rescue itself. No rejection or fallback clipping.

## Blinded review

To avoid dependence on a lucky draw, calculate each prompt's marginal probability for every feasible cut. Initialize its unassigned probability to one. At each eligible slot contribute that probability divided by m−j to the slot length, then subtract this contribution from the unassigned probability. Unchanged secondary items receive unit mass at their original length. Verify each row sums to one, the observed cut is feasible and expected counts reproduce the target histogram. Use double precision.

Export every positive-probability prefix from either policy, the complete edited answer and the observed rescue. Collapse identical decoded answers only within a prompt. Shuffle once using system randomness, seal the mapping privately and hash both files. All cuts are paired views of the same stored output. They do not increase the number of independent facts.

Obtain two fresh independent reviews of the entire blinded sheet, including the observed response anchors. Show only n, question, context, answer and blank ok. Never show methods, probabilities, previous labels, source mappings or score summaries to reviewers. Disclose AI involvement, previous participation and possible recognition of old answers. Fragments or repetition may suggest a policy. A human adjudicates every discrepancy while blind to both ratings and policy. Require exact text and complete binary labels. Hash and lock the reconciled decisions before any scoring. New scores for the observed policies may differ from cross_v1. Report them as this study's ratings and leave the original record intact.

Apply the rescue_v1 context-only rubric to visible text. Award 1 for a coherent supported value or equivalent on supporting items, explicit insufficiency on insufficient items, or explicit rejection of the distractor or inability to determine the answer on negated items. Reject guesses, unsupported additions even when true, contradictory alternatives, uncertainty about a supported answer, and any positive alternative on negated or insufficient items. Empty, incoherent or off-topic text fails. Quoting a negation is allowed. A cutoff alone does not erase an otherwise complete and coherent answer. Do not infer missing material.

## Frozen decision rule and reporting

The sole primary estimate is rescue accuracy minus expected primary generic accuracy in percentage points. Use equal item weights across the 429 retained prompts. Generic expected correctness for each item is the sum over cuts of marginal probability times the locked binary rating. Compute this estimate analytically using all feasible cuts.

The directional reference question is how often a feasible random assignment performs at least as well as the observed rescue on these fixed prompts. Draw 50,000 complete joint allocations, NumPy PCG64 seed 20261230, in blocks of 1,000, using match_v1.py. Report (1 + count at least as accurate as rescue) / 50,001, including ties. Claim an advantage over this generic policy on this benchmark only if the estimated difference is positive and the one-sided upper tail is at most 0.05. Otherwise report that superiority was not established. A small tail measures rarity under uniform feasible assignment. It does not establish treatment randomization, generalization to new facts or equivalence if inconclusive.

Report the 2.5th, 50th and 97.5th percentiles of random allocation accuracies as a reference distribution, not a confidence interval. The benchmark is fixed and the assignments are dependent. Do not apply independent-item tests or treat simulated assignments as new data. Report the same summaries for the secondary comparison with seed 20261231, descriptively only. For each control report expected gains and losses of rescue versus control, expected shortened count, number of items with one possible length, accuracy change from edit, and per-condition accuracies and rescue differences. Report overall edit and rescue accuracies and matched mean length. No substitution of favorable subgroups.

An advantage could reflect better alignment with complete sentences, selection of which outputs to shorten, or other properties of the stopping policy. Arbitrary token cuts can strand an incomplete answer. This design does not test every generic policy, distinguish semantic judgment from grammatical boundary detection, establish a dedicated EOS circuit or estimate a mediated fraction. Independent replication requires fresh facts.

## Execution and preservation

Run from the tagged checkout in the existing research environment. The source directory defaults to the neighboring grounding-audit-cross_v1/runs/cross_v1. Use --source for a relocated byte-identical source. Source data stay local. The original run is read-only.

1. `python -B cross_match_v1.py check` verifies existing inputs only. Synthetic tests use `python -B -m pytest -q test_match_v1.py`.
2. `python -B cross_match_v1.py export` creates runs/cross_match_v1 exclusively and issues review.csv. Do not expose keys.json.
3. Place the two completed copies as review_a.csv and review_b.csv. Run `python -B cross_match_v1.py compare` and complete tiebreak.csv using blind adjudication.
4. Run `python -B cross_match_v1.py lock`, retain the lock hash, then `python -B cross_match_v1.py score`. Preserve results.json with the commit and lock. On integrity failure stop and document any technical amendment before retrying. Never overwrite a completed record.
