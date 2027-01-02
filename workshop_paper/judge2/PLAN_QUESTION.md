# Our own judge, given the question

Written January 1, 2027, after seeing the results of `PLAN.md` and two round 2 reviews, and before scoring anything this way. Exploratory. A reviewer pointed out that the LLM judge saw the question and our judge did not, so our judge may have been used badly and not just be small.

**What changes.** The same entailment model and code score the same 2,493 stored answers. The passage is still the premise. The hypothesis is now the question, a space and the answer, where before it was the answer alone. One wording, fixed here. Nothing is generated or rated again.

**What we compute.** The same results as `analyse.py` gives for the LLM judge. Its first choice among the 192 edits, the place it gives the edit that was chosen, the share of redraws in which its choice loses correctness on left-out facts, and its average change on Studies 1 and 2 and the 97 earlier facts.

**What the paper will say**
- If its first choice lowered rated correctness, the paper says that seeing the question did not save the choice.
- If its first choice kept or raised rated correctness, the paper says that the same small model would have chosen better if it had seen the question, so how the judge was used mattered and not only its size.
- Its average on Studies 1 and 2 is described with the same words as before, *fell* if the interval is below zero and *inconclusive* if it includes zero.
- Either result goes in the main text in Section 6.
