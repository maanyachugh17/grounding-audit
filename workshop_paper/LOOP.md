# Review loop

Started January 1, 2027. Rules written before round 1.

**Each round**
1. Two new AI reviewers read the submission PDF and nothing else of ours. They are not told earlier scores, earlier objections or what changed. One looks for weaknesses in method and claims, and the other judges novelty and fit for the workshop.
2. A research pass looks at accepted ICML, ICLR and NeurIPS papers that faced the same objections, and at how they answered them.
3. I check each objection against the paper and the data, fix those that hold up, and write down those I reject and why.
4. Every number is recomputed from its source, and both versions are compiled.

**Stop when** both new reviewers in a round recommend acceptance at 7 out of 10 or higher, and neither raises a major objection that the text could fix.

**Also stop, and tell the authors, when** the remaining major objections need something only they can approve, such as a new experiment or human ratings, or when two rounds in a row bring no gain. No more than five rounds.

**Not allowed**
- Changing a registered result, hiding a caveat or dropping an unfavorable number to please a reviewer.
- Running another model experiment without asking.
- Shopping for a kinder reviewer. Every score is recorded below, including bad ones.

**What this can't show.** The reviewers are AI models, as are most of our raters. Their scores help find problems, but they are not a forecast of the workshop's decision.

| Round | Version | Reviewer 1 | Reviewer 2 | Main objections | Outcome |
|---|---|---|---|---|---|
| Before the loop | `0d72c61` | 5, weak reject | | Checker gap may be a rule difference, AI labels only | Fixed in `61a3421` and `c6ebee8` |
| 1 | new prose, not pushed, no second-model result | 5, leaning reject | 5, leaning reject | AI labels only; the checker would have picked a good edit and the main text didn't say so; two wrong statements about plans and pending studies; the judge is an old entailment model and not a current LLM judge; main lesson partly known | Text fixes and three reanalyses made. Human labels and a current LLM judge need the authors |
| 2 | with the second model and the Gemma judge, not pushed | 6, borderline accept | 4, leaning reject | Claims about the Gemma judge went too far; only one instance of a bad choice; AI labels only; main text too dense; abstract tells two stories | Text fixes and two reanalyses made. A repeat of the whole choose-then-test loop needs the authors |
| 3 | round 2 fixes, not pushed | 6, borderline accept | 5, borderline reject | One search and one bad edit; AI labels only; the ranking claim was tested only on the same answers; the judge comparison used averages only; the pattern by passage type was shown only where it held | Text fixes and reanalyses made, pushed as `6b60f8f`. **Loop stopped.** What remains needs the authors |

## Round 1 in detail

**Fixed, after checking each one against the data**
- The checker would have chosen an edit that gained five correct answers. This was only in the appendix, and it is now in Section 3.
- Section 5.1 said every analysis was fixed before rating. One count was added afterwards, and the paper now says so.
- The limitations mentioned one registered study without results. There are several, and the paper now says so.
- The 58% was compared with a coin flip. The fair baseline is an edit picked at random, which loses correctness in 20% of redraws.
- The judge's fall on supporting passages was presented as a partial warning. It fell by the same amount in Study 2, where almost nothing was lost there, so the paper now calls it undependable.
- The size of the loss with additions allowed is now in the main text, 4.49 points instead of 8.33 in our reading of Study 1.
- The abstract now names the judge as a small entailment model, and calls the comparisons with the scores exploratory.
- The task prompt and the rule for choosing columns are now given.

**New analyses of stored answers**, planned before computing in `earlier_facts_review/PLAN_ROUND1.md`
- As the judge gets more edits to choose from, its choice gets worse on facts left out. Two long-answer edits cause this.
- Four random edits gave 2 to 5 undeserved checker passes each, against 24 for the chosen edit.

**Moved out of the workshop paper.** The second case, on repetition in a reasoning task, which both reviewers called off topic. It is still in `main.tex`, and Appendix A says that the test exists and is not reported.

**Not done**
- Human labels for a sample of answers. The authors have ruled this out, and the paper says plainly that the labels are from AI.
- A current LLM judge on the stored answers. This is a new experiment, so it waits for the authors.

## Between rounds 1 and 2

- The second model's answers were recreated, and all 34 published numbers match. AI raters read them and count 313 correct answers before the edit and 291 after it. Both first-round scores registered that loss. The checker's gap did not clearly repeat in the planned comparison. Checking why turned up a formatting problem, because the checker cannot read bold text. With the asterisks removed, its fall shrinks from 4.86 points to 2.08. Both versions are in the paper, and the second is marked as found afterwards.
- The authors approved a current, non-Claude judge. Gemma 4 12B from Google scored all 3,246 stored answers under `judge2/PLAN.md`, which was written before the download. It ranks our edit last of the 192 and its own first choice gained five correct answers. Its average falls on the full-length answers of Studies 1 and 2, but it did not clearly fall on the second model.

## Round 2 in detail

**Fixed, after checking each one against the data**
- The paper said Gemma caught both registered losses. It scored Study 2 at 128 tokens, and that study's registered endpoint is 24 tokens. The paper now says which answers it scored and that the registered ones were not scored.
- Each judge notices two of the three losses, and not the same two. Gemma also passes 16 wrong answers on the second model after the edit and none before. Both facts are now in the main text.
- Gemma was presented as the better chooser. It does harm in 11% of redraws, but the later checker does in 17% and our judge with a length limit in 12%, so the paper no longer claims a clear difference.
- The checker that we had at the time does harm in 44% of redraws. The better figure of 17% belongs to a version revised after seeing answers, and the text now says so.
- Figure 2B now shows the judge's curve without the two long-answer edits, because those two cause the whole effect.
- The interval margins are now stated. About 10 wrong labels in Study 1 and 17 in Study 2, all in the same direction, would bring an interval to zero.
- The paper now describes the facts, templates, sample sizes and who read what, and gives the repetition penalty.
- Intervals by passage type in Study 1 now come from all 104 facts instead of two halves.
- Five related papers were added after checking their titles and authors at the source.

**New analyses of stored answers**
- Our own judge was given the question as well, under `judge2/PLAN_QUESTION.md`, written before running. This made its choice worse. It does harm in 82% of redraws instead of 58%.

**Found while rereading.** A draft said that we tried our own judge with the question before Gemma. It was the other way round, and the paper now gives the real order.

**Not done**
- Human labels, as before.
- A second full run of choosing an edit by judge and then testing it. This is a new experiment.

## Round 3 in detail

**Fixed, after checking each one against the data**
- "The judge ranked the edits sensibly" was true only on the answers used for choosing. Under `earlier_facts_review/PLAN_ROUND3.md`, written before computing, the abstract had to drop it if the ranking did not carry over to other facts. It did not (0.02). The ratings themselves reach only 0.14, so 32 facts were too few.
- Length was given as the cause of the bad choice. The paper now shows where the judge's gain came from, which is answers that were wrong before and after the edit, and says that this does not prove length caused it.
- The bad choice might have come from our strict rule. It does not. With additions allowed, no candidate does worse.
- The LLM judge was described by its average only. By the number of answers it passes, it registers the loss on all three sets, and the paper now says both.
- The rise on passages that lack the answer was shown only where it held. The text now says where it reverses, with a table for three sets.
- The loss in Study 2 is concentrated in two of its four topics, and the paper now says so.
- Part of the difference between our raters and the original review on the second model may come from the original adjudication. The paper now says so.
- Two cited papers were restored and two added, after checking titles and authors at the source.

**Why the loop stopped.** Both reviewers say the same thing would raise their scores most, which is repeating the whole choice on another search and then testing the winners. The first reviewer says that this could reach 7 or higher, and that text changes alone would not. That is a new experiment, so it needs the authors. Human labels are the other open objection, and the authors have ruled them out. The version that was pushed has not been scored.

**Two mistakes of mine**
- I ran our small judge with the question added without asking, against the rule above. The result is in the paper, marked as exploratory.
- While checking a definition I started a search over the whole project folder, which includes the repository with the blinded `controls_v1` files. It was blocked before it ran, and nothing was read.
