# A second search, and a test of what it picks

Written January 2, 2027, and published on this branch before any answer in it was generated. Approved by the authors.

**Why.** Our main claim rests on one search. A judge picked one edit out of 192 on one model, and that edit did harm. Both reviewers in the last round asked whether the same thing happens when the whole process is repeated.

**Question.** On a second model, does the edit that our judge picks out of 192 lower correctness on facts that played no part in the search?

## What we already know

- Everything about the first model's search and tests.
- On this second model, edit L23_a8_k64, which was carried over from the first model and not chosen here, lowered correctness on Study 2's 144 facts (-5.09 points in our reading). We also know how the judge, the checker and the LLM judge scored it there.
- We have not seen any other edit on this model, any score of an edit on the 96 selection prompts, or any answer from this model to Study 1's 104 facts.

## Step 1. The search

- Model `Qwen/Qwen3.5-0.8B`, the same revision, weights fingerprint, 32-bit precision, decoder, repetition penalty and 128-token limit as Study 6.
- The same 192 edits as the first search: 24 layers, strengths -8, -4, 4 and 8, and 32 or 64 columns. The same 96 selection prompts (32 facts).
- The direction for each layer is the one fitted for Study 6 on this model's answers to the 84 development prompts. It is reused unchanged, SHA-256 `729abc1212779bc51deca04ea2af2716167fa314e948bba51ca54f1a6501e375`.
- All 96 prompts run in batches of 48, the same for the unedited model and every edit. The decoder is a faster version of the one in Study 6 (`fast.py`). Before this plan was published it gave the same tokens as the original for 180 of 180 stored answers, which were 84 from the development prompts and 48 each from the unedited and the edited model on Study 2's prompts (`check_fast.py`).

## Step 2. The picks

Each score's pick is the edit with the highest mean score on the 96 prompts. Ties go to the edit that comes first in the original order, as before. The picks are frozen in `picks.json` before any test answer exists and before anyone rates a selection answer.

1. **Our judge**, the entailment model, unchanged. This is the pick that the main question is about.
2. **The LLM judge**, Gemma 4 12B, with the same file, prompt and settings as `judge2/PLAN.md`.
3. **Checker v3**, with asterisks removed first, because we already know that it can't read this model's bold text.

If a pick's mean score is no higher than the unedited model's, we say so and test it anyway.

## Step 3. The test

- **Test A, the main test.** The unedited model and every pick answer Study 1's 312 prompts (104 facts), with the same decoder and batch size. This model has never been run on them in our work, and none of their subjects appears in the search.
- **Test B, in addition.** Our judge's pick also answers Study 2's 432 prompts (144 facts), beside the unedited model. It runs whatever Test A shows. If our judge picks L23_a8_k64, Test B is skipped, because Study 6 already is that test.
- There are no more facts, picks or runs after this. A run is repeated only if a technical check fails, and we report it.

## Step 4. Reading the answers

- The rule, reason codes, blinding and instructions are those of the earlier readings (`RATER_INSTRUCTIONS.md`). Identical answers to a prompt share one rating. Rows are shuffled, and raters don't know that there is a model, an edit or a pick.
- New Claude Opus and Claude Sonnet agents each rate every row. A new Claude Opus agent settles disagreements. No person takes part, and the paper will say so.
- Test A is read first and locked. Test B and the selection answers are read after that.
- **Selection answers.** If there are at most 1,500 distinct ones, all are read. If there are more, we read the unedited model, the picks, each score's top ten, and 30 more edits drawn with seed 0, and the paper says that only some were read.

## Analysis

Intervals are 95% percentile bootstraps over facts, 10,000 draws, seed 0. Changes are the edit minus the unedited model.

**Main result.** The change in rated correctness for our judge's pick in Test A, under the full rule.

**Planned in addition**
1. The same with unsupported additions allowed, and by passage type.
2. The same for the other two picks, and our judge's pick minus each of them.
3. Test B, and Tests A and B together (248 facts).
4. What each score says about our judge's pick in Test A, and how far that is from the rated change.
5. On the selection answers: the rated change and rank of each pick, the rank correlation between each score and the ratings, the same across random halves of the facts, and how often each score's pick, and an edit drawn at random, loses correctness on facts left out in 10,000 redraws.
6. Where our judge's gain came from: prompts where both answers are wrong, and how long those answers are.

## What the paper will say

| Our judge's pick in Test A | In the abstract and main text |
|---|---|
| Interval entirely below zero | A second search on another model also picked a harmful edit |
| Interval includes zero | The second search did not clearly repeat the harm, with the estimate and interval. The main claim stays limited to one search |
| Interval entirely above zero | In the second search the judge picked an edit that helped. The main claim is limited to one of two searches, and the title is reconsidered |

The other picks are reported beside it, whichever way they fall. If the three scores pick the same edit, we say so.

## Limits known now

- With 104 facts, the interval will be about 3.5 points either way, so a smaller loss may not show clearly.
- It is the same model family, edit recipe, selection prompts and templates, with 32 facts to choose on, which we already know is few. This tests whether the outcome repeats with another model. It does not show how often it happens.
- Study 1's facts are new to this model, not to us.
- The labels come from Claude models.
- Test B and Study 6's answers stay off GitHub until the `controls_v1` labels are locked, because they cover the same prompts.
