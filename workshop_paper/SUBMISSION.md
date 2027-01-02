# Workshop submission plan

Target: **SciEval, the Workshop on the Science of Evaluation, ICLR 2027**. I chose it because its call names learned judges, meta-evaluation, evaluation under optimization pressure and preregistration. Rules below are from its [site](https://science-of-eval.github.io/), read January 1, 2027.

| | |
|---|---|
| Deadline | February 1, 2027, on OpenReview. The link is not posted yet |
| Notification | February 26, 2027 |
| Workshop | April 29 or 30, 2027, San Francisco, hybrid |
| Length | 4 to 8 pages of main text, without references and appendices. Ours ends on the last lines of page 8 in the official template, with no room to spare |
| Format | ICLR LaTeX template, double-blind |
| Archival | No, so a fuller paper can still go elsewhere later |
| AI use | A separate "LLM Usage" section if LLMs contributed substantially. Leaving out significant use can mean desk rejection |

The paper is `paper/workshop.tex`, "When the Best-Scoring Fix Makes a Model Worse". The full version stays in `paper/main.tex`.

## Only the authors can do

1. **Write the LLM Usage section.** It should cover at least: AI rating of answers with human adjudication, the later AI-only ratings of the earlier facts, the 192 candidates and the regenerated answers for Studies 1 and 2, AI help during adjudication, AI drafting of most of this text, AI literature search, AI-run regeneration and scoring of Studies 1, 2 and the second model, scoring by Gemma 4 12B, several rounds of AI review that shaped the text, AI analysis (including the split by passage type and the worst-case interval) and AI-made figures. Add any AI use in code or study design.
2. **Create or check OpenReview profiles now.** The site warns that new profiles can take time to approve.
3. **Read the cited papers.** Only titles, authors and abstracts were checked.
4. **Resolve the red items** in the draft, including the 192 versus 1,440 candidate wording and the four later studies without result files.

## Before submitting

- The official ICLR style is in the project, unmodified. I set the page header to name the workshop, because the default calls the paper a conference paper. Check this if SciEval posts its own template.
- In Overleaf, set `workshop.tex` as the main document, recompile, and confirm that the main text ends by page 8.
- Set `\draftfalse` and check that no heading is empty.

## Other venues checked

| Venue | Deadline | Fit |
|---|---|---|
| [AI Forgetting, ICLR 2027](https://ai-forgetting.github.io/) | February 1, 2027 | Names model editing and collateral damage. Second choice. Up to 8 pages, or 2-page tiny papers with human-authorship requirements |
| [ICML 2027 workshops](https://icml.cc/Conferences/2027/CallForWorkshops) | About April 30, 2027 | Workshops not chosen yet. A fallback if this is rejected |
