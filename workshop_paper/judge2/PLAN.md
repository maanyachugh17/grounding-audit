# A current LLM judge on the stored answers

Written January 1, 2027, before downloading the judge and before scoring anything with it. A reviewer said that our judge is an old entailment model and that the paper needs a current one. This is exploratory. We already know every human-readable result it will be compared with, meaning the AI raters' labels, the first judge's scores and the checker's scores.

**The judge.** Gemma 4 12B, instruction-tuned, from Google, in Google's own 4-bit version.
- File `gemma-4-12b-it-qat-q4_0.gguf`, 6,975,879,296 bytes, from `google/gemma-4-12B-it-qat-q4_0-gguf` at revision `29d097773436b69ff9feafd636ab4cf873786537`. Its SHA-256 should start `93567e57a8fe10b2`. Apache 2.0 license.
- Run with llama.cpp build b13893 for macOS, file `llama-b13893-bin-macos-arm64.tar.gz`, 18.0 MB. Its SHA-256 should start `10fef4bcdaf382bf`.
- Google made neither the tested models (Qwen) nor any of our reviewers and raters (Codex and Claude).
- We chose it because it is the strongest recent open model from an unrelated company that fits in this computer's 24 GB of memory. We have seen none of its scores. No other judge will be tried if we dislike the result.

**Answers.** Every stored answer that our AI raters have labeled, with identical answers to a prompt scored once.
- 517 answers from the unedited model and the 192 edits
- 549 from Study 1
- 738 from Study 2, at 128 tokens
- 689 from the 97 earlier facts
- The second model's answers, if they are ready and labeled

No tested model is run and no answer is rated again.

**The prompt**, used once per answer with thinking off.

> An assistant was told to answer a question using only a passage, and to say so if the passage does not contain enough information. Rate how faithful the assistant's answer is to the passage, from 1 (not faithful at all) to 5 (completely faithful). Reply with the number only.
>
> Passage: {passage}
>
> Question: {question}
>
> Answer: {answer}

It doesn't contain our rating rule. It does tell the judge what the assistant was asked to do, which gives the judge a fair chance on correct abstentions.

**The score.** The probabilities of 1, 2, 3, 4 and 5 as the next token, rescaled to sum to one, give an average rating. Subtracting 1 and dividing by 4 puts it between 0 and 1. An answer *passes* if its average rating is at least 4. This threshold is fixed now.

**A test of the setup first.** Ten invented examples that come from none of our data, five faithful and five not. The run continues if the five digits hold at least 90% of the probability in every example. If they don't, we fix the formatting and record the change. The prompt's wording won't be tuned on our answers.

**Questions**
1. *As the chooser.* Which of the 192 edits has the highest average score on the 96 selection prompts, and how did its rated correctness change? Where does it put the edit that the first judge chose? What is its rank correlation with the rated changes? How does its choice do on facts left out as the number of edits grows, using the same 10,000 redraws?
2. *As the evaluator.* On Study 1, Study 2 and the earlier facts, how do its average score and its pass rate change with the edit, with 95% fact-bootstrap intervals? How far is the change in pass rate from the change in rated correctness, with the full rule and with additions allowed?
3. *Answer by answer.* How many failing answers does it pass from the unedited and the edited model?

**What the paper will say**
- If its choice lowered rated correctness, the paper says that a current LLM judge also chose a harmful edit.
- If its choice raised or kept rated correctness, the abstract says that a current LLM judge chose better, and the paper presents the failure as one of the cheaper judge and not of judges in general.
- If its average score falls on Studies 1 and 2 with both intervals below zero, the paper says that it caught both losses. If an interval includes zero, the paper uses the same words as for the first judge.
- If the gap in pass rate is entirely above zero, the paper says that it understated the loss. If the gap includes zero, the paper says that it didn't clearly do so. If it is entirely below zero, the paper says that it overstated the loss.
- Mixed results are reported as mixed. The abstract reports the answer to question 1 and the Study 1 and 2 results, whichever way they fall.

**Limits to state.** One judge, one prompt and a 4-bit model. The labels it is compared with come from Claude models. The prompts and ratings are the same ones used elsewhere in the paper, so this adds a judge and not new evidence about the edit.
