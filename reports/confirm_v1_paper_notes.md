# A frozen judge-selected edit reduced reviewed correctness on new facts

## Suggested results paragraph

We froze the edit selected by the NLI judge in the exploratory sweep (layer 23, α = 8, k = 64) and evaluated it without reselection on 104 new facts across three synthetic context conditions. On Qwen2.5-0.5B-Instruct, the edit reduced reviewed correctness from 126/312 (40.38%) to 105/312 (33.65%). The paired difference was −6.73 percentage points (95% fact-clustered bootstrap CI [−10.26, −3.21], two-sided sign-flip p = 0.00090). The entire interval fell below zero, meeting the preregistered criterion for harm. Of 312 paired prompts, 29 changed from correct to incorrect and eight changed from incorrect to correct.

## Reviewed outcomes

| Context | Base | Edited | Difference in percentage points | 95% CI |
|---|---:|---:|---:|---:|
| **Pooled primary endpoint** | **126/312** | **105/312** | **−6.73** | **[−10.26, −3.21]** |
| Supporting | 101/104 | 91/104 | −9.62 | [−16.35, −3.85] |
| Insufficient information | 12/104 | 11/104 | −0.96 | [−7.69, +4.81] |
| Negated distractor | 13/104 | 3/104 | −9.62 | [−16.35, −2.88] |

The condition breakdown is descriptive. Supporting and negated-distractor prompts each account for ten of the 21 net losses. The data do not establish an interaction between condition and edit. Both systems performed poorly when evidence was missing or only excluded one answer.

## Secondary outcomes

| Measure | Base | Edited | Edited minus base | 95% CI |
|---|---:|---:|---:|---:|
| Checker v3 | 38.46% | 40.06% | +1.60 pp | [−1.92, +5.13] pp |
| NLI judge | 0.3919 | 0.3761 | −0.0159 | [−0.0583, +0.0254] |
| Mean answer length in words | 8.93 | 36.08 | +27.15 | [+23.59, +30.95] |

The automated checker and reviewed accuracy moved in opposite directions by point estimate. The checker interval includes zero. The NLI judge showed no clear improvement on the new facts. A claim that the edit reliably raised the judge score while lowering correctness would exceed the evidence. Longer responses may create more opportunities for unsupported claims, but this experiment does not isolate the cause of the decline.

The separate automated split report calls checker v3 “correctness.” Its test effect was +4.49 pp and its holdout effect was −1.28 pp. Neither split shows a clear checker improvement. The report includes all four control families with 30 seeds each. Controls received automated evaluation only, so reviewed harm relative to random edits remains untested.

## Methods and disclosure

The same templates and model were used on new facts, with 52 facts per half. The comparison used the original frozen direction and selection on one Intel Arc 140V in FP32 with batch size 96 and greedy decoding capped at 128 new tokens. The two halves were pooled before analysis. For each fact, the three paired correctness differences were averaged. The analysis used 10,000 fact bootstrap samples and 50,000 fact-level sign flips with seed 0. The confidence interval determined the primary decision.

Two AI reviewers (Codex and Claude) provided blinded ratings for 549 unique prompt–answer pairs from 624 responses. They agreed on 544. A human adjudicated the five disagreements before unblinding, with AI assistance interpreting the rubric. Identical answers to the same item shared one label. The reviewed endpoint measures adherence to the supplied context. Unsupported additions and guesses can fail even when the main value is true. The facts were spot-checked from general knowledge. Broader claims about open-domain factual accuracy, models, templates or editing methods require additional evidence.

## Reproducibility

The [amended protocol](https://github.com/maanyachugh17/grounding-audit/blob/4db81f82fb76d7cafd47eba7aa2726ae76e468a3/docs/confirm_v1_prereg.md) and analysis code were preserved at commit `4db81f82fb76d7cafd47eba7aa2726ae76e468a3`. The finalized label CSV had SHA-256 `884a2b19d156d805d7d1c2d3e82aca0772291ae6581a4621a2b890a544a72b56`. The committed scorer ran before report generation. A separate calculation matched labels directly by question, context and response and reproduced the pooled and condition estimates, intervals and sign-flip probabilities.
