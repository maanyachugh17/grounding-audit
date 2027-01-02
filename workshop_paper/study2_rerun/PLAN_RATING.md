# Reading Study 2's regenerated answers in full

Written before any of these answers was rated. Post hoc and exploratory. Known already: the published reviewed counts, and the judge and checker scores of these same answers. No model is run.

**Why.** A reviewer says the checker's gap may only reflect a stricter reading rule, because the checker never tests for unsupported additions. On the earlier facts the gap nearly closed for checker v3 when additions were allowed. This asks the same on new facts.

**Rating.** The 128-token answers of the unedited and edited models, one rating per distinct prompt and answer. Same rule, blinding and reason codes as `earlier_facts_review/PLAN.md`. Claude Opus and Claude Sonnet rate every row, and a third fresh AI rater settles disagreements. No human is involved.

**Analysis.** 95% percentile bootstraps over the 144 facts, 10,000 draws, seed 0.
1. Compare rated counts with the published ones, in total (191 and 149) and by passage type (143/9/39 and 141/6/2). This tests our raters against the original reviewers, which were Codex and Claude with a human settling disagreements.
2. Checker v3 and v2 against the reading, under the full rule and with additions allowed (reason U counted as correct): undeserved passes, undeserved fails, and the checker's change minus the reading's.
3. What the paper says: if v3's gap with additions allowed is entirely above zero, a rule difference does not explain all of it on these facts. If not, the paper says a rule difference may explain it. Either way both are reported.
