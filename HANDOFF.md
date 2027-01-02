# Handoff: workshop paper and the ICML draft

Updated 2027-01-02. This replaces the paper status in `ICML_HANDOFF.md`. That file is still right about the original studies.

**Stop here if you will settle the `controls_v1` disagreements.** Don't open `workshop_paper/` or read further until those labels are locked. It discusses how the same edits behave on the same 432 prompts. Any other agent can read on, but must not open `controls_v1` outputs, reviews, calibration values or mappings on any branch. `first_v1_prereg.md` also seems to mention a `controls_v1` outcome, so avoid it while blinded.

**This repository needs to be made private.** It is public now, so anyone can read the draft and review notes of a double-blind submission. Only the owner can change this. Ask the owner to do it under Settings, General, Danger Zone, Change visibility, and check that collaborators still have access afterwards. Until then, add nothing that shouldn't be public.

## Goal

An acceptable submission to SciEval, an ICLR 2027 workshop, by February 1, 2027. It needs 4 to 8 pages of main text, double-blind. The longer ICML draft is separate, and its deadline is January 22, 2027.

## What changed

| Paper | Before | Now |
|---|---|---|
| `paper/main.tex`, the ICML draft | Ported from a Google Doc, with results marked pending | All eight finished studies are in, the failed joint replication is stated plainly, and the figures are new. Title and framing kept |
| `paper/workshop.tex`, new | Didn't exist | "When the Best-Scoring Fix Makes a Model Worse". It follows one edit from the judge's choice to the harm it did. Stopping and rescue are in the appendix |

The workshop paper's claim moved as evidence came in. Older text or memory may still hold the earlier versions.

1. It first said that the automated scores hid the loss. Study 2's answers were then scored, and both scores caught that loss. "Hidden" now applies to Study 1 only.
2. It then said that the judge ranked edits well and only its top pick was bad. On facts left out, that agreement vanished (0.02), and even the full ratings barely predict themselves (0.14). 32 facts were too few.
3. It now says that the judge's favorite was second worst of 192, that its gain came from longer answers that were still wrong, and that it did harm in both registered tests. Gemma 4 12B, a current LLM judge, ranks the same edit last.

New since December 29: answers recreated for Studies 1, 2 and 6, which match every published number compared (19, 14 and 34); AI ratings of all 192 candidates and the 97 earlier facts; the Gemma judge; three rounds of AI review.

## Verified

- 336 number checks pass on `6b60f8f`, the current Overleaf version. Both papers compile in draft and submission mode, and the main text fits in 8 pages.
- No names or links in the submission PDF.

## Not verified

- Cited papers were checked by title, authors and abstract, not read in full.
- No person has rated any of the new labels. They come from Claude models. Never call them human validation.
- AI reviewers last gave 6 and 5 out of 10. The version with those fixes has not been scored.

## Next steps

1. **Ask the owner to make the repository private**, as described at the top. Done when `gh repo view --json visibility` says `PRIVATE`.
2. **Started on the other side and paused on January 2 at 36 of 192 edits, so don't start a second copy:** the whole choice repeated on Qwen3.5-0.8B, with 192 edits, each judge's pick, and a test on facts new to that model. The plan and result go in `workshop_paper/search2/`.
3. Settle the 70 `controls_v1` disagreements and lock the labels. Then the held-back answer files can be added (`workshop_paper/README.md` lists them).
4. Confirm the original search size. The frozen file says 192, while `ICML_HANDOFF.md` says 1,440, which looks like the random-search pool.
5. Find the original random-search files. Those numbers came from pasted text.
6. Give the exact versions of the two AI reviewers used in the registered studies.
7. Say what happened in `first_v1`, `smol_first_v1`, `strength_v1`, `geometry_v1` and the Qwen3-0.6B run. The papers mention them only as registered without results.
8. Authors only: the LLM Usage section, which is empty and can cause a desk rejection, and OpenReview profiles.

## Rules to keep

- Edit the papers in Overleaf. `workshop_paper/paper/` is a copy. Pull first and never force push.
- Every number comes from a file, with its interval and sample size. Label each result preregistered, exploratory or descriptive, and don't pool studies that share facts.
- Plain prose: few colons, no labels opening paragraphs, numbers in tables. `PROSE_NOTES.md` has the reasons.
- Keep names, emails and blinded material out of new files, even once the repository is private.

## Where things are

Read `workshop_paper/README.md` for the folder map, `CHANGES.md` for each number's source, `LOOP.md` for review scores and objections, and `SUBMISSION.md` for venue rules. Nothing outside `HANDOFF.md` and `workshop_paper/` changed on this branch, `research/workshop-paper`.
