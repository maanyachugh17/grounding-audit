# Second model (Study 6, `cross_v1`): recreated answers, scores and a full AI reading

Plan: `PLAN.md`, written before the download. Status: exploratory. The reviewed results were already known. The raters are AI systems. None of this is human validation.

## The recreation

All 34 numbers compared with the recorded ones match (`fidelity.json`, largest difference 0.0000017). The published, human-adjudicated counts can therefore stay attached to these answers.

## What the raters found

Claude Opus 5.6 and Claude Sonnet 5.6 agreed on 744 of 753 distinct answers (kappa 0.974). A third rater, a fresh Claude Opus 5.6, settled nine. Ratings locked before scoring, hash `c6ebb92c030f19ee`.

| | Before the edit | After | Change (95% interval) |
|---|---|---|---|
| Published review | 297/432 | 274/432 | -5.32 [-8.33, -2.55] |
| Our raters, full rule | 313 | 291 | -5.09 [-7.18, -3.01] |
| Our raters, additions allowed | 313 | 295 | -4.17 [-6.48, -1.85] |
| Checker v3 | 253 | 232 | -4.86 [-7.64, -1.85] |
| Checker v2 | 253 | 229 | -5.56 [-8.33, -2.78] |
| Judge, mean score | 0.494 | 0.407 | -0.086 [-0.130, -0.043] |

Our counts differ from the published ones by more than five, so the paper says so, as planned.

## The planned comparison

Checker v3's change minus the raters' change, additions allowed, is -0.69 points [-3.47, +2.08]. It includes zero. Under the plan the paper says that the gap did not clearly repeat on a second model, and that both scores registered the loss there.

## Two checks added afterwards

**Seven "e.g." answers** (`sensitivity.py`). Seven edited answers say the information is missing and then name an example. The raters passed four and failed three. Counting all seven as correct gives -1.39 [-4.17, +1.39], and all seven as wrong gives +0.23 [-2.31, +2.78]. The conclusion holds either way.

**Bold text** (`markdown.py`, `markdown_judge.py`). The second model writes in Markdown, with asterisks in 339 of 432 answers before the edit and 366 after. The checker matches plain strings and fails many of them. With asterisks removed it passes 301 and 292, so its fall shrinks to -2.08 [-4.86, +0.69]. The gap becomes +3.01 [+0.69, +5.32] under the full rule and +2.08 [-0.23, +4.63] with additions allowed. The judge hardly moves, at -0.092 [-0.136, -0.048]. Studies 1 and 2 contain no asterisks.

So the checker's agreement with the raters on this model is partly an accident. This check was made after seeing the result and is reported that way.

## Limits

Same 144 facts as Study 2. The judge did not pick this edit here. The direction was refitted. Study 6's rescue answers were not scored or read.
