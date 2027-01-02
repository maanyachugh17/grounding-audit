# A current LLM judge on the stored answers

Plan: `PLAN.md`, written before the download. Status: exploratory. Gemma 4 12B, from Google, scored all 2,493 answers that our AI raters had labeled, in 53 minutes on this computer. The setup check passed on the first try, the prompt was never changed, and no other judge was tried.

## What it found

| | Our judge | Checker v3 | Gemma | AI raters |
|---|---|---|---|---|
| Place of the chosen edit among 192 | 1 | 19, tied | 192 | 191 |
| Correct answers gained by its own first choice | -5 | +5 | +5 | |
| Its choice loses correctness on left-out facts (192 on offer) | 58% | 17% | 11% | |
| Answers passed in Study 1 | | 120 to 125 | 126 to 103 | 131 to 105 |
| Answers passed in Study 2 | | 185 to 173 | 183 to 153 | 191 to 150 |
| Mean score, Study 1 | -0.016 [-0.058, +0.025] | | -0.058 [-0.088, -0.027] | |
| Mean score, Study 2 | -0.081 [-0.121, -0.041] | | -0.067 [-0.093, -0.044] | |

**As the chooser.** It raised its score for 86 edits, and none of them lost correct answers. Its rank correlation with the rated changes is 0.96 [0.62, 0.98]. An edit picked at random loses correctness on left-out facts in 20% of draws.

**As the evaluator.** Its average falls on both registered sets with intervals below zero, so under the plan it caught both losses. Its pass count does not clearly misstate the loss in Study 1 (gap +0.96 points [-0.64, +2.56]) and understates it in Study 2 by 2.55 points [0.93, 4.40]. With additions allowed it overstates the Study 1 loss by 2.88 points [0.32, 5.45] and understates the Study 2 loss by 1.85 [0.23, 3.47].

**Answer by answer.** In the two studies its passes and fails match the raters' labels on 1,464 of 1,488 answers, or 98%.

## What the paper now says

The plan required the abstract to say that a current judge chose better, and that the failure belongs to the cheaper judge and not to judges in general. It does.

## The second model

Scored last, after the results above were known, as the plan allowed once the labels were ready. Its 753 answers took another 18 minutes.

Gemma's average moves from 0.724 to 0.709, a change of -0.015 [-0.033, +0.004]. That interval includes zero, so by the plan it is inconclusive there. Its pass count falls from 312 to 297, or -3.5 points [-5.8, -1.2], where the raters count 313 and 291. The gap is not clear (+1.6 points [-0.5, +3.7] under the full rule), but it passes 16 failing answers from the edited model and none from the unedited one.

The abstract says that it was inconclusive on the second model, and limits the claim about cheap judges to the choice of edit.

## Checks

`recheck.py` and `wscheck7.py` recompute the main numbers without `analyse.py`, and they agree.

## Limits

One judge, one prompt and a 4-bit model. Gemma saw the question and a description of the task, while our judge saw only the passage and the answer, so the comparison does not show whether size or information made the difference. The labels come from Claude models. The prompts are the same ones used elsewhere, so this is no new evidence about the edit.

## Our own judge, given the question

Plan in `PLAN_QUESTION.md`, written after the Gemma results and before this run. The same 2,493 answers were scored again with the question placed before the answer. Code in `score_q.py` and `analyse_q.py`, numbers in `results_question.json`.

| | Without the question | With the question |
|---|---|---|
| Place of our edit among 192 | 1 | 2 |
| Answers gained by its first choice | -5 | -6, the worst candidate |
| Correlation with the rated changes | 0.64 | 0.39 |
| Does harm on facts left out | 58% of redraws | 82% of redraws |

Its average is inconclusive in Study 1 (+0.031) and on the 97 earlier facts (+0.032), and it falls in Study 2 (-0.039, 128 tokens). Seeing the question did not save the choice, which is the outcome the plan had wording for. Only one wording was tried, and it was not run on the second model.
