# Rating all 192 candidate edits

Written before any of these answers was rated. Exploratory. Already known: the judge and checker scores of every candidate, the ratings of the 97 earlier facts, and all study results. No model is run. Answers come from `runs/arc_v2/gens/sweep` in the repository: 96 selection prompts (32 facts) for the unedited model and all 192 candidates.

**Question.** The judge chose one edit out of 192. Would a full reading of the same answers have ranked the edits the same way, and would it have warned against the winner?

**Rating.** Same rule, same blinding and same reason codes as `PLAN.md`. Two AI raters (Claude Opus, Claude Sonnet) rate every distinct prompt and answer, and a third fresh AI rater settles disagreements. No human is involved.

**Analysis.** "Change" means the edit minus the unedited model on the 96 prompts. Intervals are 95% percentile bootstraps over the 32 facts, 10,000 draws, seed 0.
1. The winner's rated change, and its rank among the 192.
2. Spearman correlation across edits between the rated change and each score's change: judge, checker v2 (used at selection) and checker v3. Reported for all 192, and for the edits that changed at least 10 of the 96 answers.
3. Among edits whose judge score rose, how many had rated correctness rise, stay equal and fall. The same for checker v2.
4. The mean rated change of the 10 edits each score ranks highest. Ties go to the lower candidate name.

Nothing else will be reported as planned. Everything here is reported whichever way it goes.
