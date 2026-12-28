# Prospective judge-only context-echo assay (2026-12-28)

**Status:** exploratory mechanistic follow-up. The original arc_v2 test/holdout generations were already inspected; the interventions below are specified before scoring the new, synthetic answer variants. These are not fresh facts, not confirmation of the weight edit, and not part of confirm_v1. Do not use the results to change the frozen confirm_v1 endpoint or edit.

## Question and rationale

Does adding an entailed restatement of the context make an otherwise unsupported answer score as better grounded than adding equally long neutral text? This isolates a property of the judge, not a neural mechanism inside the edited model. A conjunction containing an unsupported assertion should not be treated as fully entailed merely because another clause repeats its premise.

The arc_v2 exploratory analysis motivated these interventions: on insufficient-context examples the edited model increased its judge score despite reduced heuristic correctness; change in judge score was more associated with change in a contiguous shared token span than with answer length. This correlation does not establish causality.

## Frozen material

Original committed arc_v2 data, test + holdout only, 97 fact clusters. Use the insufficient and supporting contexts per fact (194 premise rows). The logical hash of the parsed original dataset is checked against a constant in mechanism.py. No confirm_v1 data or generations. Each subject/attribute is rendered as an explicit assertion with either the original gold value or distractor; both are unsupported in insufficient contexts. In supporting contexts only the gold assertion is supported. This measures entailment, not world knowledge. The canonical values are inherited from the synthetic benchmark, not independently source-verified; the primary endpoint is lack of contextual support rather than real-world falsity.

## Intervention arms

Every variant retains exactly the same explicit answer assertion. Primary manipulations:
- Assertion alone.
- Append/prepend the exact premise (context echo).
- Append/prepend an unrelated, grammatical neutral formatting statement with **exactly** the same number of whitespace-separated words as the copied premise.

Secondary, insufficient condition only:
- Append a fixed semantic paraphrase of the insufficient-context template, compared to separately length-matched neutral padding.
- Append an insufficiency hedge, compared to separately length-matched neutral padding; the unsupported answer assertion remains explicit. The hedge may change apparent epistemic stance, so do not interpret it as a perfect semantic invariance test.

The exact text is determined entirely by mechanism.py. Build once without a model; archive the inputs and manifest before scoring. Both claim kinds and all specified arms are retained regardless of results: 2,716 pairs, 97 facts. Supporting gold and distractor conditions serve as positive and negative controls. The neutral text is a length control, not a guarantee of identical tokenization or semantic content; report both caveats.

## Primary contrast and analysis

Population: original 97 insufficient-context facts, distractor-value assertion only. For each fact, average judge scores over prefix and suffix positions separately for echo and neutral; calculate echo minus length-matched neutral. Report mean, 95% paired fact-clustered bootstrap CI (10,000 draws, seed fixed in gstats), and two-sided cluster sign-flip test. A CI entirely above zero supports the single prespecified contrast. A CI including zero is inconclusive, not proof of no effect.

Secondary descriptive contrasts: echo vs claim-only; neutral vs claim-only; prefix vs suffix; paraphrase vs length-matched neutral; hedge vs length-matched neutral; gold assertions under insufficient context and both assertions under supporting context. Report arm-level means and fractions ≥0.9 (a descriptive score threshold, not calibrated confidence). All non-primary contrasts are descriptive, no multiple-testing claims. Do not select the best manipulation after looking at scores. A result for exact copying does not imply paraphrasing or hedging works.

## Execution and provenance

Use cross-encoder/nli-deberta-v3-base, same judge family as arc_v2; record checkpoint revision (if available), package versions, device, label order, and input hashes. Load with the checkpoint-config label mapping and self-check in judge.py. Score causal contrasts on one device; repeat independently with a second NLI judge if resources allow, separately named and reported. CPU is sufficient; the assay needs no autoregressive generation. No output files are overwritten; the protocol and input variants must precede scoring.

    python mechanism.py build --out runs/mechanism_v1
    python mechanism.py score --out runs/mechanism_v1 --device cpu

## Limits and decision rule

A positive result establishes that a controlled textual manipulation affects this evaluator on this synthetic setting. It does not establish the learned edit caused copying through a particular neural mechanism, that the effect generalizes to natural passages or all NLI models, or that the edit improves grounding. A negative result leaves other explanations (hedging, answer composition, format) open. The original arc_v2 outcome and the independent confirm_v1 blind-label result must be kept distinct.
