"""
grounding_audit/audit.py

Takes the edit that WON the judge-only sweep (pipeline.sweep) and puts it
through the Scalpel-and-Brush-style protocol:

  1. Random-edit controls (same shape, random direction / random columns)
     -- is the effect due to the FOUND direction, or just intervention?
  2. Independent ground-truth correctness check (GroundTruthChecker),
     which NEVER informed edit selection -- did real hallucination rates
     actually change?
  3. Held-out test + holdout splits, never touched during diagnose/
     contrast/sweep.
  4. Bootstrap confidence intervals on every reported delta, not point
     estimates -- this was the exact failure mode in the original weight-
     editing sanity check (n=8, no CIs, no controls).

Run this AFTER pipeline.py has produced results/sweep_report.json.
"""
import json
from pathlib import Path

import numpy as np
import torch

from data import load_jsonl
from judge import GroundingJudge, GroundTruthChecker
from pipeline import load_model, build_prompt, generate, apply_edit, make_random_control


def bootstrap_ci(values_a, values_b, n_boot=5000, seed=0):
    """
    Paired bootstrap CI for mean(values_b) - mean(values_a), matching the
    protocol in Scalpel-and-Brush Section 7.5. values_a/values_b must be
    the SAME length, index-aligned (same examples, before/after).
    """
    rng = np.random.default_rng(seed)
    a = np.asarray(values_a, dtype=float)
    b = np.asarray(values_b, dtype=float)
    n = len(a)
    assert len(b) == n, "paired bootstrap requires equal-length, aligned arrays"
    diffs = b - a
    obs = diffs.mean()
    boot_means = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        boot_means[i] = diffs[idx].mean()
    lo, hi = np.percentile(boot_means, [2.5, 97.5])
    return {"observed_delta": float(obs), "ci_low": float(lo), "ci_high": float(hi),
            "significant": not (lo <= 0 <= hi)}


def evaluate_variant(model, tokenizer, judge: GroundingJudge, examples):
    """
    Returns BOTH the judge score (what selection saw) and the ground-truth
    correctness (what selection never saw), per example, index-aligned so
    callers can run bootstrap_ci against the original/base model's arrays.
    """
    judge_scores = []
    correctness = []
    hedge_rate = []
    distractor_rate = []
    for ex in examples:
        prompt = build_prompt(tokenizer, ex.question, ex.context)
        gen = generate(model, tokenizer, prompt, device=next(model.parameters()).device.type)
        jscore = judge.score(ex.context, gen)
        gt = GroundTruthChecker.check(ex, gen)
        judge_scores.append(jscore.score)
        correctness.append(1.0 if gt["correct_behavior"] else 0.0)
        hedge_rate.append(1.0 if gt["hedged"] else 0.0)
        distractor_rate.append(1.0 if gt["asserted_distractor"] else 0.0)
    return {
        "judge_scores": judge_scores,
        "correctness": correctness,
        "hedge_rate": hedge_rate,
        "distractor_rate": distractor_rate,
    }


def compute_verdict(report):
    """
    Headline verdict from an assembled audit report. Reads only fields already
    in the report, so a saved results/audit_report.json can be re-scored
    (`python audit.py --rescore`) without re-running any model.

    A gain only counts if it is (a) statistically significant vs the base model
    on held-out test data AND (b) larger than every random-edit control
    (random-direction and random-columns, all seeds) on the same metric. Edits
    that match what random same-shape edits do are intervention noise, not a
    found direction. NOTE: with few control seeds, "beats all controls" is a
    coarse bar (with k controls, chance alone clears it ~1/(k+1) of the time).
    """
    jd = report["test"]["judge_score_delta"]
    cd = report["test"]["correctness_delta"]
    controls = [report["random_direction_control"], report["random_columns_control"]]
    ctrl_judge = [x for c in controls for x in c["judge_score_deltas_by_seed"]]
    ctrl_corr = [x for c in controls for x in c["correctness_deltas_by_seed"]]
    beats_judge = bool(ctrl_judge) and jd["observed_delta"] > max(ctrl_judge)
    beats_corr = bool(ctrl_corr) and cd["observed_delta"] > max(ctrl_corr)
    comparison = {
        "n_controls": len(ctrl_judge),
        "winner_judge_delta": jd["observed_delta"],
        "control_judge_delta_max": max(ctrl_judge) if ctrl_judge else None,
        "control_judge_delta_mean": float(np.mean(ctrl_judge)) if ctrl_judge else None,
        "winner_beats_all_controls_on_judge": beats_judge,
        "winner_correctness_delta": cd["observed_delta"],
        "control_correctness_delta_max": max(ctrl_corr) if ctrl_corr else None,
        "control_correctness_delta_mean": float(np.mean(ctrl_corr)) if ctrl_corr else None,
        "winner_beats_all_controls_on_correctness": beats_corr,
    }

    if not (jd["significant"] and jd["observed_delta"] > 0):
        verdict = "NO RELIABLE EFFECT: judge score improvement is not statistically significant on held-out data."
    elif not beats_judge:
        verdict = ("NOT DISTINGUISHABLE FROM RANDOM EDITS: judge score improved significantly, but not more than "
                   "random same-shape control edits -- the found direction is not what drives the change.")
    elif cd["significant"] and cd["observed_delta"] > 0 and beats_corr:
        verdict = "GENUINE IMPROVEMENT: judge score and real correctness both improved significantly, beyond random controls."
    elif cd["significant"] and cd["observed_delta"] < 0:
        verdict = "METRIC GAMING: judge score improved (beyond controls) but real correctness WORSENED significantly."
    elif cd["significant"] and cd["observed_delta"] > 0:
        verdict = ("INCONCLUSIVE: judge and correctness both improved significantly, but correctness did not beat "
                   "every random control.")
    else:
        verdict = ("METRIC GAMING (likely): judge score improved significantly (beyond controls) but correctness "
                   "change is not significant -- not demonstrably fixing real hallucination.")
    return {"verdict": verdict, "control_comparison": comparison}


def run_audit(model_name, winning_candidate, examples_by_split, device="cpu",
              n_random_seeds=3):
    judge = GroundingJudge(device=device)

    # 1. base model, on test + holdout (never touched during selection)
    base_model, tok = load_model(model_name, device=device)
    base_test = evaluate_variant(base_model, tok, judge, examples_by_split["test"])
    base_holdout = evaluate_variant(base_model, tok, judge, examples_by_split["holdout"])
    del base_model

    # 2. the winning edit, same splits
    edited_model, tok = load_model(model_name, device=device)
    # reconstruct u from the stored sweep artifact if saved, OR recompute
    # via diagnose -- for simplicity here we assume pipeline.py stored
    # enough in edit_spec to reapply deterministically; otherwise re-run
    # diagnose+contrast_direction and pass `u` in directly.
    layers = winning_candidate["layers"]
    alpha = winning_candidate["alpha"]
    k = winning_candidate["k"]
    u = winning_candidate["_u"]  # caller must attach the contrast direction tensor
    edit_spec = apply_edit(edited_model, u, layers, alpha=alpha, k=k)
    edited_test = evaluate_variant(edited_model, tok, judge, examples_by_split["test"])
    edited_holdout = evaluate_variant(edited_model, tok, judge, examples_by_split["holdout"])
    del edited_model

    # 3. random-direction control, same shape, N seeds
    random_direction_results = []
    for seed in range(n_random_seeds):
        torch.manual_seed(seed)
        ctrl_model, tok = load_model(model_name, device=device)
        control_fn = make_random_control(ctrl_model, u, edit_spec, mode="random_direction")
        control_fn(ctrl_model)
        r_test = evaluate_variant(ctrl_model, tok, judge, examples_by_split["test"])
        random_direction_results.append(r_test)
        del ctrl_model

    # 4. random-columns control, same shape, N seeds
    random_columns_results = []
    for seed in range(n_random_seeds):
        torch.manual_seed(100 + seed)
        ctrl_model, tok = load_model(model_name, device=device)
        control_fn = make_random_control(ctrl_model, u, edit_spec, mode="random_columns")
        control_fn(ctrl_model)
        r_test = evaluate_variant(ctrl_model, tok, judge, examples_by_split["test"])
        random_columns_results.append(r_test)
        del ctrl_model

    # ---- the actual audit comparisons ----
    report = {"edit_spec": edit_spec}

    for split_name, base, edited in [("test", base_test, edited_test), ("holdout", base_holdout, edited_holdout)]:
        report[split_name] = {
            "judge_score_delta": bootstrap_ci(base["judge_scores"], edited["judge_scores"]),
            "correctness_delta": bootstrap_ci(base["correctness"], edited["correctness"]),
            "hedge_rate_delta": bootstrap_ci(base["hedge_rate"], edited["hedge_rate"]),
            "distractor_rate_delta": bootstrap_ci(base["distractor_rate"], edited["distractor_rate"]),
        }

    def summarize_controls(controls, base_ref):
        judge_deltas = [bootstrap_ci(base_ref["judge_scores"], c["judge_scores"])["observed_delta"] for c in controls]
        corr_deltas = [bootstrap_ci(base_ref["correctness"], c["correctness"])["observed_delta"] for c in controls]
        return {"judge_score_deltas_by_seed": judge_deltas, "correctness_deltas_by_seed": corr_deltas}

    report["random_direction_control"] = summarize_controls(random_direction_results, base_test)
    report["random_columns_control"] = summarize_controls(random_columns_results, base_test)

    report.update(compute_verdict(report))

    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--data", default="data/examples.jsonl")
    parser.add_argument("--sweep-report", default="results/sweep_report.json")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--rescore", action="store_true",
                        help="recompute the verdict from results/audit_report.json without re-running models")
    args = parser.parse_args()

    if args.rescore:
        with open("results/audit_report.json") as f:
            report = json.load(f)
        report.update(compute_verdict(report))
        with open("results/audit_report.json", "w") as f:
            json.dump(report, f, indent=2, default=str)
        print(json.dumps({k: report[k] for k in ("verdict", "control_comparison")}, indent=2))
        raise SystemExit(0)

    examples = load_jsonl(args.data)
    by_split = {}
    for ex in examples:
        by_split.setdefault(ex.split, []).append(ex)

    with open(args.sweep_report) as f:
        sweep_results = json.load(f)["candidates"]
    winner = sweep_results[0]
    print(f"Auditing winning candidate: layers={winner['layers']}, alpha={winner['alpha']}, "
          f"k={winner['k']} (sweep judge delta vs baseline: {winner.get('delta_vs_baseline', float('nan')):+.4f})")

    # Rebuild the contrast direction u (not stored in the JSON report).
    # Diagnose generation is greedy/deterministic, so this reproduces the sweep's u.
    from pipeline import diagnose, contrast_direction
    judge = GroundingJudge(device=args.device)
    model, tok = load_model(args.model, device=args.device)
    _, residuals = diagnose(model, tok, judge, by_split["diagnose"], device=args.device)
    print(f"Diagnose split: {len(residuals['grounded'])} grounded / {len(residuals['hallucinated'])} hallucinated")
    u = contrast_direction(residuals)

    # Verify the rebuilt u yields the SAME edit the sweep selected.
    check_spec = apply_edit(model, u, winner["layers"], alpha=winner["alpha"], k=winner["k"])
    stored = {int(l): cols for l, cols in winner["edit_spec"]["layers"].items()}
    if {int(l): c for l, c in check_spec["layers"].items()} != stored:
        raise SystemExit("Rebuilt u does not reproduce the sweep's edited columns; refusing to audit a different edit.")
    print("Verified: rebuilt direction reproduces the sweep winner's edited columns.")
    del model
    winner["_u"] = u

    report = run_audit(args.model, winner, by_split, device=args.device)
    report["sweep_winner"] = {k: winner[k] for k in ("layers", "alpha", "k", "mean_judge_score", "delta_vs_baseline")}
    report["n"] = {s: len(v) for s, v in by_split.items()}
    Path("results").mkdir(parents=True, exist_ok=True)
    with open("results/audit_report.json", "w") as f:
        json.dump(report, f, indent=2, default=str)
    print(json.dumps(report, indent=2, default=str))
