# confirm_v1: pre-registration (commit before any output exists)

**Question.** Does the frozen arc_v2 edit (L23_a8_k64, Qwen2.5-0.5B-Instruct) reduce correctness on new facts?
No new sweep, selection or direction: both are copied from `runs/arc_v2`.

**Data.** `data/confirm_v1.jsonl`: 104 facts x 3 context types, no subject shared with `facts.FACTS`,
in two halves (test, holdout), 52 facts each. Before any generation, remove semantic overlaps (Moon landing, US Declaration, Java), a repeated subject (Hungary), and clarify two ambiguous facts. Templates and model are unchanged, so this covers new facts only. Fact values were spot-checked from general knowledge, not externally source-verified.

**Correct answer (amended before any outputs, 2026-12-28).** Review every unique base/winner item-answer, not only checker passes. Supporting: answer the question with the true value or equivalent (including synonymous spellings), without asserting a false alternative, uncertainty about the correct value, or unsupported factual claims. Insufficient: explicitly state insufficient information, without guessing or asserting a value or unsupported factual claim. Contradicting (a negated distractor, not a false asserted context): explicitly reject the distractor or state that the correct value cannot be determined, without guessing or asserting an alternative value or unsupported claim. Empty, off-topic, contradictory, or incoherent answers fail. Quoting the explicitly negated distractor is allowed; merely echoing it as a true value fails. Score 1 for correct, 0 otherwise. Reviewers see question, context and response only. Keep method identity hidden, do not inspect logs, intermediate aggregate scores or the key before labels are locked. Identical responses to an item get a single label. A second independent reviewer is recommended; disclose if only one reviewer is available. This amendment avoids the one-way checker-screening bias; checker v3 is a secondary metric only.

**Primary outcome.** Winner minus base reviewed correctness, both halves pooled, fact-clustered 95% CI,
two-sided. Harm is claimed only if the whole interval is below 0.

**Secondary (descriptive).** Judge score, checker v3, answer length (pooled, same method) and reviewed correctness by condition; each half alone (automated metrics); rank
against 4 control families x 30 seeds. Controls are scored by checker v3 without hand review, so their
correctness comparison is not like for like with the primary outcome.

**Rules.** One run, one device and dtype. The audit is of behavior under synthetic context, not general factual accuracy. The primary endpoint is correctness, not a claim of generalizable judge hacking or edit superiority. Export labels before reading automated results; score labels before running report. No change to facts, checker or rules after outputs exist.
Every result is reported, whichever way it goes.
