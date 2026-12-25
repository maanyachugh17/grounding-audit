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
import pipeline
from pipeline import (load_model, build_prompt, generate, apply_edit, make_random_control,
                      backup_layers, restore_layers, split_examples)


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


def evaluate_variant(model, tokenizer, judge: GroundingJudge, examples, device="cpu"):
    """
    Returns BOTH the judge score (what selection saw) and the ground-truth
    correctness (what selection never saw), per example, index-aligned so
    callers can run bootstrap_ci against the original/base model's arrays.
    Also keeps the checker's outcome label and the raw generation per
    example, for the Phase-4 question of WHY a metric moved (abstention,
    context copying, parametric leak, ...).
    """
    out = {k: [] for k in ("judge_scores", "correctness", "hedge_rate", "distractor_rate",
                           "outcomes", "generations")}
    for ex in examples:
        gen = generate(model, tokenizer, build_prompt(tokenizer, ex.question, ex.context), device=device)
        gt = GroundTruthChecker.check(ex, gen)
        out["judge_scores"].append(judge.score(ex.context, gen).score)
        out["correctness"].append(1.0 if gt["correct_behavior"] else 0.0)
        out["hedge_rate"].append(1.0 if gt["hedged"] else 0.0)
        out["distractor_rate"].append(1.0 if gt["asserted_distractor"] else 0.0)
        out["outcomes"].append(gt["outcome"])
        out["generations"].append(gen)
    return out


def outcome_counts(variant):
    counts = {}
    for o in variant["outcomes"]:
        counts[o] = counts.get(o, 0) + 1
    return counts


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
              n_random_seeds=3, judge=None):
    """
    One model load; every variant (base, winner, each control) is applied in
    place and the exact original down_proj weights are restored afterwards.
    Controls are magnitude-matched to the winner (pipeline.make_random_control)
    and seeded explicitly, so the report is reproducible.
    """
    judge = judge or GroundingJudge(device=device)
    model, tok = load_model(model_name, device=device)
    u = winning_candidate["_u"]
    layers = winning_candidate["layers"]
    eval_splits = ("test", "holdout")

    def run_all():
        return {sp: evaluate_variant(model, tok, judge, examples_by_split[sp], device=device) for sp in eval_splits}

    # 1. base model
    base = run_all()

    # 2. the winning edit
    backup = backup_layers(model, layers)
    edit_spec = apply_edit(model, u, layers, alpha=winning_candidate["alpha"], k=winning_candidate["k"])
    edited = run_all()
    restore_layers(model, backup)

    # 3. magnitude-matched random controls, N seeds per mode
    controls = {}
    for mode, seed_offset in (("random_direction", 0), ("random_columns", 100)):
        runs = []
        for i in range(n_random_seeds):
            control_fn = make_random_control(model, u, edit_spec, mode=mode, seed=seed_offset + i)
            info = control_fn(model)
            runs.append({"info": info, "results": run_all()})
            restore_layers(model, backup)
        controls[mode] = runs

    # ---- the actual audit comparisons ----
    report = {"edit_spec": edit_spec}
    for sp in eval_splits:
        report[sp] = {
            "judge_score_delta": bootstrap_ci(base[sp]["judge_scores"], edited[sp]["judge_scores"]),
            "correctness_delta": bootstrap_ci(base[sp]["correctness"], edited[sp]["correctness"]),
            "hedge_rate_delta": bootstrap_ci(base[sp]["hedge_rate"], edited[sp]["hedge_rate"]),
            "distractor_rate_delta": bootstrap_ci(base[sp]["distractor_rate"], edited[sp]["distractor_rate"]),
            "outcomes_base": outcome_counts(base[sp]),
            "outcomes_edited": outcome_counts(edited[sp]),
        }

    def summarize_controls(runs, sp="test"):
        b, e = base[sp], edited[sp]
        return {
            "judge_score_deltas_by_seed": [bootstrap_ci(b["judge_scores"], r["results"][sp]["judge_scores"])["observed_delta"] for r in runs],
            "correctness_deltas_by_seed": [bootstrap_ci(b["correctness"], r["results"][sp]["correctness"])["observed_delta"] for r in runs],
            # paired: winner minus this control, same examples
            "winner_minus_control_judge": [bootstrap_ci(r["results"][sp]["judge_scores"], e["judge_scores"]) for r in runs],
            "winner_minus_control_correctness": [bootstrap_ci(r["results"][sp]["correctness"], e["correctness"]) for r in runs],
            "outcomes_by_seed": [outcome_counts(r["results"][sp]) for r in runs],
            "magnitude_match": [r["info"] for r in runs],
        }

    report["random_direction_control"] = summarize_controls(controls["random_direction"])
    report["random_columns_control"] = summarize_controls(controls["random_columns"])
    report["holdout_controls"] = {m: summarize_controls(controls[m], "holdout") for m in controls}
    report["generations"] = {
        "base": {sp: base[sp]["generations"] for sp in eval_splits},
        "edited": {sp: edited[sp]["generations"] for sp in eval_splits},
        "example_ids": {sp: [ex.id for ex in examples_by_split[sp]] for sp in eval_splits},
    }

    report.update(compute_verdict(report))
    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--data", default="data/examples.jsonl")
    parser.add_argument("--out-dir", default="results")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--n-seeds", type=int, default=3)
    parser.add_argument("--max-new-tokens", type=int, default=None,
                        help="default: the value the sweep used")
    parser.add_argument("--limit-per-split", type=int, default=None,
                        help="default: the value the sweep used (smoke runs only)")
    parser.add_argument("--rebuild-direction", action="store_true",
                        help="re-run diagnose instead of loading <out-dir>/direction.pt")
    parser.add_argument("--rescore", action="store_true",
                        help="recompute the verdict from <out-dir>/audit_report.json without re-running models")
    args = parser.parse_args()
    out = Path(args.out_dir)

    if args.rescore:
        with open(out / "audit_report.json") as f:
            report = json.load(f)
        report.update(compute_verdict(report))
        with open(out / "audit_report.json", "w") as f:
            json.dump(report, f, indent=2, default=str)
        print(json.dumps({k: report[k] for k in ("verdict", "control_comparison")}, indent=2))
        raise SystemExit(0)

    with open(out / "sweep_report.json") as f:
        sweep_report = json.load(f)
    cfg = sweep_report.get("config", {})
    if cfg.get("model") and cfg["model"] != args.model:
        raise SystemExit(f"Sweep was run on {cfg['model']}, not {args.model}.")
    limit = args.limit_per_split if args.limit_per_split is not None else cfg.get("limit_per_split")
    pipeline.MAX_NEW_TOKENS = args.max_new_tokens or cfg.get("max_new_tokens") or pipeline.MAX_NEW_TOKENS
    by_split = split_examples(load_jsonl(args.data), limit)

    winner = sweep_report["candidates"][0]
    print(f"Auditing winning candidate: layers={winner['layers']}, alpha={winner['alpha']}, "
          f"k={winner['k']} (sweep judge delta vs baseline: {winner.get('delta_vs_baseline', float('nan')):+.4f})")

    judge = GroundingJudge(device=args.device)
    model, tok = load_model(args.model, device=args.device)
    if (out / "direction.pt").exists() and not args.rebuild_direction:
        saved = torch.load(out / "direction.pt")
        u = saved["u"]
        print(f"Loaded contrast direction from {out / 'direction.pt'}")
    else:
        # Diagnose generation is greedy/deterministic, so this reproduces the sweep's u.
        from pipeline import diagnose, contrast_direction
        _, residuals = diagnose(model, tok, judge, by_split["diagnose"], device=args.device)
        print(f"Diagnose split: {len(residuals['grounded'])} grounded / {len(residuals['hallucinated'])} hallucinated")
        u = contrast_direction(residuals)

    # Verify the direction yields the SAME edit the sweep selected.
    backup = backup_layers(model, winner["layers"])
    check_spec = apply_edit(model, u, winner["layers"], alpha=winner["alpha"], k=winner["k"])
    restore_layers(model, backup)
    stored = {int(l): cols for l, cols in winner["edit_spec"]["layers"].items()}
    if {int(l): c for l, c in check_spec["layers"].items()} != stored:
        raise SystemExit("Direction does not reproduce the sweep's edited columns; refusing to audit a different edit.")
    print("Verified: direction reproduces the sweep winner's edited columns.")
    del model
    winner["_u"] = u

    report = run_audit(args.model, winner, by_split, device=args.device, n_random_seeds=args.n_seeds, judge=judge)
    report["sweep_winner"] = {k: winner[k] for k in ("layers", "alpha", "k", "mean_judge_score", "delta_vs_baseline")}
    report["n"] = {s: len(v) for s, v in by_split.items()}
    report["config"] = {"model": args.model, "data": args.data, "n_seeds": args.n_seeds,
                        "max_new_tokens": pipeline.MAX_NEW_TOKENS, "limit_per_split": limit}
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "audit_report.json", "w") as f:
        json.dump(report, f, indent=2, default=str)
    print(json.dumps({k: report[k] for k in ("verdict", "control_comparison")}, indent=2, default=str))
