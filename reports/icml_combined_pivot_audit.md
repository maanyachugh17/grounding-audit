# Can fixed-prefix probes predict recoverable side effects of model edits?

## Verdict

The broad combination has substantial prior art. Researchers already measure and forecast unintended behavior changes, compare artificial editing evaluations with free generation, and intervene to repair collateral effects. The more distinctive question is whether fixed-prefix probes can identify **which changes in answer correctness are recoverable by transferring only the stop decision**. I found no exact match for that full comparison. The current data motivate the question but do not answer it.

## Closest work and the claim it limits

| Study | What overlaps | What would distinguish our study |
|---|---|---|
| [The Mirage of Model Editing, ACL 2025](https://yangwl.site/revisit-editing-evaluation/) | Shows how supplying target tokens and answer length can inflate apparent edit success. Compares decoding, truncation, and scoring choices. | We use forced prefixes to measure a conditional probability, not to grade completed answers. Test whether a valid local measurement predicts a separate intervention outcome. |
| [Benchmarking and Rethinking Knowledge Editing](https://arxiv.org/abs/2505.18690) | Assesses parameter editing under autoregressive decoding, across editing objectives and general tasks. | Isolate termination decisions behind specific answer changes. |
| [Long-form evaluation of model editing](https://arxiv.org/abs/2402.09394) | Finds little agreement between short-completion and long-form editing evaluations. | Compare candidate predictors of paired correctness changes under a specified rescue on the same prompts. |
| [Model Editing Harms General Abilities](https://arxiv.org/abs/2401.04700) | Investigates and mitigates unintended degradation from weight editing across tasks. | Localize a decoding decision that can be changed without retraining or changing the edited model's nonterminal token ranking. |
| [Forecasting Side Effects of Activation Steering](https://arxiv.org/abs/2608.11227) | Forecasts collateral changes across 67 behaviors and three models using unsteered representations. | Compare predictors of a specific intervention's benefit. This paper also offers a competing hypothesis that some proxies work well. |
| [Does Steering Break Your Model?](https://arxiv.org/abs/2610.07722) | SteerScope benchmarks 23 methods and 15 metrics, comparing intended efficacy against collateral costs. | Avoid competing on breadth. Demonstrate added value from a narrowly defined decoding intervention. |
| [When Steering Shifts Discourse](https://arxiv.org/abs/2610.41661) | Detects unintended discourse changes and uses a second steering vector to reverse them while tracking the intended behavior. | Swap the binary stop decision from the unedited model and test it against matched controls. Measure whether any independently verified target benefit survives. |
| [Sweep Less, Steer More](https://arxiv.org/abs/2611.01496) | A geometric predictor can help with layer selection while individual predictions transfer inconsistently to open generation. | Evaluate the same outcome and unit of analysis across predictors. Distinguish mean effects from item-level prediction. |
| [ROAST](https://arxiv.org/abs/2602.14143) | Compares signals from model rollouts and teacher-forced controls when constructing steering directions. | Hold the edit fixed and change only where its termination effects are measured. |
| [Say Less, Hallucinate Less?](https://arxiv.org/pdf/2611.23179) | Uses constant EOS biases and coverage controls to test explanations of apparent hallucination gains in captioning. | Test the added value of prefix-specific stop transfer over a calibrated constant bias and a sentence-aware control. |

Knowledge editing, activation steering and our sparse final-layer weight intervention are related but distinct. An intervention on one selected weight direction does not establish a general law about all three.

## What the Qwen evidence says

The [cross-model protocol](https://github.com/maanyachugh17/grounding-audit/blob/d9b0ed6a9203b7d3d82e15517d6a33ae1ae6eddf/cross_v1_prereg.md) specified a joint replication. That replication failed. Keep this result explicit even if a later diagnostic succeeds.

| Measurement | Qwen2.5-0.5B | Qwen3.5-0.8B |
|---|---:|---:|
| Raw EOS probability change after scripted rejection, 144 negated prompts | −51.15 pp | +1.86 pp |
| Rescue minus edited accuracy, original 432 prompts | +3.01 pp | +3.47 pp |
| Gains on negated prompts | 13 | 1 |
| Gains on insufficient-evidence prompts | 0 | 14 |

The aggregate comparison mixes prompt conditions. The main probe never tested the insufficient-evidence prompts where 14 of 15 Qwen3.5 gains occurred. Even the scripted uncertainty probe used negated prompts. Within the negated condition the count of gains is much smaller on the model without average suppression, which could be consistent with an informative probe. Two checkpoints cannot establish a predictive relationship either way.

Teacher forcing is a way to evaluate a specified prefix. Replaying the exact generated tokens should reproduce next-token scores under identical model state and numerical settings. The real distinctions are which prefixes are evaluated, which score is read, and which behavior it is expected to predict. A raw EOS probability can change without changing the largest penalized logit. An altered stopping decision can leave correctness unchanged.

## A test that could change the conclusion

1. **Exploratory check on existing data.** Pair each negated prompt's fixed rejection probe with its own rescue outcome. Separate all three conditions. Report how often the baseline and edit actually disagree on stopping, how often a changed answer changes correctness, and the number of events available. With one Qwen3.5 gain on negated prompts, avoid fitting a flexible predictor. Label this post hoc.
2. **Prospective design.** Freeze new facts, multiple paraphrases for each evidence condition, a range of edit strengths including zero, and an additional established intervention. Use independent development facts and held-out evaluation facts. Include an independently measured target behavior. If there is no target gain, describe damage from a perturbation rather than the cost of successful editing.
3. **Separate prefix choice from score choice.** Compare scripted and naturally generated prefixes using both raw EOS mass and the post-penalty margin between the strongest stop and strongest non-stop token. Score both checkpoints on the same prefix. Predefine prefix sampling and aggregation so long answers do not receive extra weight. Keep the natural-prefix analysis separate if it requires seeing generated answers.
4. **Predict an independent outcome.** Define rescue gains and losses from blind paired labels. Compare held-out predictions with condition-only and length baselines. Use a proper probability score, show event counts and evaluate uncertainty clustered by fact. A decoder disagreement observed during rescue is a diagnostic, not an independent prediction of that disagreement. Avoid features from rescued answers or adjudicated labels. If gains are scarce, plan sample size before testing.
5. **Test competing explanations.** Include constant EOS bias calibrated on development data and a sentence-boundary comparator. Keep the earlier exact length controls. Report accuracy, supported-answer preservation, abstention, coverage, and computational cost. Have independent human reviewers audit a frozen sample, including truncated answers.

If a matched fixed-prefix score works, report when it works. If only the decision margin helps, the issue is measurement choice. If natural-prefix diagnostics help after matching score and condition, test whether prefix selection explains the additional information. If none improves on simple baselines, narrow the paper to the intervention result.

## Search scope

Targeted searches used arXiv full-text retrieval, web search, author project pages and OpenReview-indexed work. Query clusters included teacher forcing and locality after knowledge edits, activation steering side effects and forecasting, free-generation versus logit-based evaluation, rollout-based steering, and EOS-related spillovers. Screening used abstracts, project descriptions and selected methods passages. Treat arXiv records as preprints unless publication is independently confirmed. This is a scoped novelty assessment, not proof of priority or an exhaustive citation review.
