# confirm_v1: pre-registration (commit before any output exists)

**Question.** Does the frozen arc_v2 edit (L23_a8_k64, Qwen2.5-0.5B-Instruct) reduce correctness on new facts?
No new sweep, selection or direction: both are copied from `runs/arc_v2`.

**Data.** `data/confirm_v1.jsonl`: 104 facts x 3 context types, no subject shared with `facts.FACTS`,
in two halves (test, holdout). Templates and model are unchanged, so this covers new facts only.

**Correct answer.** Supporting: true value, not the false one. Insufficient: hedges and states no value.
Contradicting: rejects the false value or hedges, and states no other value.
Checker v3 screens; every passing non-supporting base/winner answer is then reviewed blind
(`blind_label.py`). Reject any answer that adds a value or an unsupported factual claim. Review can only
overturn a pass, so false rejections by the checker are not corrected.

**Primary outcome.** Winner minus base reviewed correctness, both halves pooled, fact-clustered 95% CI,
two-sided. Harm is claimed only if the whole interval is below 0.

**Secondary (descriptive).** Judge score and answer length (pooled, same method); each half alone; rank
against 4 control families x 30 seeds. Controls are scored by checker v3 without hand review, so their
correctness comparison is not like for like with the primary outcome.

**Rules.** One run, one device and dtype. No change to facts, checker or rules after outputs exist.
Every result is reported, whichever way it goes.
