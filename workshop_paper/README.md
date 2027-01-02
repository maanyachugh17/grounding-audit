# Workshop paper and supporting work

This folder holds the workshop version of the paper and everything behind it, as of January 2, 2027. The target is SciEval, an ICLR 2027 workshop, due February 1, 2027. This repository is public, so anything here can be read by anyone.

Start with `workshop_submission.pdf`, then `CHANGES.md` for what changed and where each number comes from. `LOOP.md` has the AI reviews and their scores, and `SUBMISSION.md` lists what the authors still need to do. `paper/` is a copy of the Overleaf project at commit `6b60f8f`. Overleaf is still the place to edit it.

| Folder | What it holds |
|---|---|
| `paper/` | LaTeX source and figures for the ICML draft (`main.tex`) and the workshop paper (`workshop.tex`) |
| `study1_rerun/`, `study2_rerun/`, `study6_rerun/` | Recreated answers for Study 1, and plans, code and results for Studies 1, 2 and 6 |
| `earlier_facts_review/` | AI ratings of the 192 candidate edits and the 97 earlier facts, with the analyses |
| `judge2/` | Gemma 4 12B as a second judge |
| `checks/`, `pipeline/` | Scripts that recheck the paper's numbers and build the LaTeX |
| `figure_scripts/` | Figure code |

The answer labels come from AI raters. No person rated these answers, and they are not human validation.

## Files held back to protect `controls_v1`

`controls_v1` still has 70 disagreements to settle without knowing which policy wrote each answer. Its review sheet covers the edited and rescued answers from both models on the 432 prompts of `length_v1`. The reruns of Studies 2 and 6 recreate those same answers, with the model names and AI ratings next to them. Reading them before the labels are locked would break the blinding, so they are not in this branch. They can be added once the labels are locked. These are the SHA-256 values of the complete files.

| File | Status | SHA-256 of the complete file |
|---|---|---|
| `study2_rerun/answers.json` | held back | `8bc91283de01522bb875b4ff0fa4fa9e44ae2121044b9ecb03330405becc727d` |
| `study2_rerun/rating_key.json` | held back | `46249e6ad34ffff2dd3f55f480d973c80367eb1eabb9a117abc46b5f2b326fb8` |
| `study2_rerun/ratings.csv` | held back | `719a8591dad9e87973afa6d712106a77b832f08ae39d086ba2eff235c6a5bc35` |
| `study2_rerun/scores.json` | held back | `75ff23456fd70e01032c8a052a10b244b3f1c9ec30da68f4d5543ebbd2fa496d` |
| `study6_rerun/answers.json` | held back | `c028878e1f4df25f7efdd8be85ab86bdbcf1eb911088cb9ba9c45b55a8733272` |
| `study6_rerun/rating_key.json` | held back | `f89d368ab7005b59003403b19398d068964409d2cb108eb3db9bca7f8b6bfedc` |
| `study6_rerun/ratings.csv` | held back | `c6ebb92c030f19eed2e407cbbe56376db47562684b5a89957585324075c6becc` |
| `study6_rerun/scores.json` | held back | `3a28eaca9de6d3ffa0f3416966e85fcb776842ea8781ecace16c31c4b8e5783b` |
| `judge2/scores_second.json` | held back | `a0316bd304c3d0e37405a89f4da32e1c60b114528cfea58399352851b4285df7` |
| `judge2/scores.json` | Study 2 rows removed | `a48546631492c62069d7727ca5de7b4d5d8bbd3a835c62716f27548581b1e3dd` |
| `judge2/scores_question.json` | Study 2 rows removed | `62dd6e509b5a0ea5406cee4d9dace62903688395fd1dd5c70da94ba3ba5a1a94` |

`CHANGES.md`, `LOOP.md` and the paper give totals for those two studies but no individual answers. Nothing here comes from the sealed `controls_v1` outputs, which were not opened.

Some scripts in `checks/` and `study*_rerun/` need the held files or local model weights, so they won't all run from this branch alone.
