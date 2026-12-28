#!/usr/bin/env python3
"""Unified experiment CLI.   python cli.py {sweep,audit,report} --run NAME [options]

Stages are separated so the final holdout cannot influence selection:
  sweep : diagnose -> direction u + localization -> evaluate every candidate on the SWEEP split
          (judge score AND correctness recorded) -> freeze a JUDGE-ONLY selection (frozen_selection.json).
  audit : refuses to run unless frozen_selection.json exists. Evaluates base, zero-strength, winner and
          {random_direction, random_columns, random_layers, fully_random} x N seeds on TEST and HOLDOUT.
  report: tables from saved per-example rows only (no model).
Runs are written to runs/NAME/ and never overwritten; --resume continues an identical config."""
from __future__ import annotations
import argparse, hashlib, json, sys, time
from pathlib import Path
import numpy as np
import torch

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from data import load_jsonl
from gstats import (cluster_sign_flip_p, holm, paired_cluster_bootstrap, rank_vs_controls, tost_equivalence)
from judge import GroundingJudge
from pipeline import apply_edit, contrast_direction, diagnose, localize_writers, make_random_control, load_model
from provenance import collect, register
from runner import arr, delta_norms, edit_session, evaluate, pick_device, snapshot_down_proj, weights_fingerprint

FAMILIES = ("random_direction", "random_columns", "random_layers", "fully_random")


def run_dir(name): return ROOT / "runs" / name
def jdump(p, o): Path(p).parent.mkdir(parents=True, exist_ok=True); Path(p).write_text(json.dumps(o, indent=2, default=str))
def jload(p): return json.loads(Path(p).read_text())
def cand_id(c): return f"L{'-'.join(map(str, c['layers']))}_a{c['alpha']:g}_k{c['k']}"


def split_examples(args):
    ex = load_jsonl(args.data); by = {}
    for e in ex: by.setdefault(e.split, []).append(e)
    if args.limit:
        by = {k: v[: args.limit] for k, v in by.items()}
    return by


def setup(args, create):
    rd = run_dir(args.run)
    cfg = {k: v for k, v in vars(args).items() if k not in ("cmd", "resume")}
    if (rd / "config.json").exists():
        old = jload(rd / "config.json")
        keys = ("model", "data", "dtype", "max_new_tokens", "batch_size", "limit", "alphas", "ks", "layer_mode")
        if args.cmd != "sweep":
            return rd, old  # audit/report always use the saved sweep config
        if not args.resume:
            sys.exit(f"{rd} exists; use --resume to continue it (same config) or choose a new --run name.")
        diff = {k: (old.get(k), cfg.get(k)) for k in keys if k in old and k in cfg and old[k] != cfg[k]}
        if diff: sys.exit(f"config differs from the saved run: {diff}")
    elif create:
        rd.mkdir(parents=True, exist_ok=True); jdump(rd / "config.json", cfg)
    return rd, cfg


def load_all(args):
    device = pick_device(args.device)
    dtype = {"fp32": torch.float32, "bf16": torch.bfloat16}[args.dtype]
    model, tok = load_model(args.model, device=device, dtype=dtype)
    judge = GroundingJudge(device=device)
    return model, tok, judge, device


# ------------------------------------------------------------------------------------------- sweep
def cmd_sweep(args):
    rd, cfg = setup(args, create=True)
    by = split_examples(args)
    model, tok, judge, device = load_all(args)
    snap = snapshot_down_proj(model)
    fp0 = weights_fingerprint(model)
    jdump(rd / "provenance.json", {**collect(cfg, device, args.data, model), "weights_fingerprint": fp0})
    register(rd, args.run, args.kind, "sweep-started", args.note)
    ev = lambda ex, store: evaluate(model, tok, judge, ex, store, device, args.max_new_tokens, args.batch_size)

    if (rd / "direction.pt").exists():
        blob = torch.load(rd / "direction.pt"); u, gaps = blob["u"], blob["gaps"]
    else:
        _, residuals = diagnose(model, tok, judge, by["diagnose"], device=device)
        u, gaps = contrast_direction(residuals, return_gap=True)
        torch.save({"u": u, "gaps": gaps, "n_grounded": len(residuals["grounded"]),
                    "n_hallucinated": len(residuals["hallucinated"])}, rd / "direction.pt")
    ranked = localize_writers(model, u, top_k_layers=u.shape[0], gaps=gaps)
    jdump(rd / "localization.json", [{"layer": l, "residual_gap": g, "write_mass": m, "score": s} for l, g, m, s in ranked])

    n_layers = u.shape[0]
    top = [r[0] for r in ranked]
    layer_sets = [[l] for l in range(n_layers)] if args.layer_mode in ("single", "all") else []
    if args.layer_mode in ("ranked", "all"):
        layer_sets += [top[:2], top[2:4]]
    if args.layer_mode == "all":
        layer_sets += [top[:4]]
    cands = [{"layers": ls, "alpha": a, "k": k} for ls in layer_sets for a in args.alphas for k in args.ks]
    base_rows = ev(by["sweep"], rd / "gens" / "sweep" / "base.jsonl")
    base = {"judge": float(arr(base_rows, "judge_score").mean()), "correct": float(arr(base_rows, "correct_behavior").mean())}
    done = {json.loads(l)["id"]: json.loads(l) for l in open(rd / "sweep_candidates.jsonl")} if (rd / "sweep_candidates.jsonl").exists() else {}
    t0 = time.time()
    for i, c in enumerate(cands):
        cid = cand_id(c)
        if cid in done: continue
        with edit_session(model, c["layers"]):
            spec = apply_edit(model, u, c["layers"], alpha=c["alpha"], k=c["k"])
            norms = delta_norms(model, snap)
            rows = ev(by["sweep"], rd / "gens" / "sweep" / f"{cid}.jsonl")
        rec = {"id": cid, **c, "judge": float(arr(rows, "judge_score").mean()),
               "correct": float(arr(rows, "correct_behavior").mean()), "perturbation_norm": norms["total"],
               "edit_spec": {int(k): v for k, v in spec["layers"].items()},
               "loc_score": float(np.mean([r[3] for r in ranked if r[0] in c["layers"]])),
               "residual_gap": float(np.mean([r[1] for r in ranked if r[0] in c["layers"]])),
               "write_mass": float(np.mean([r[2] for r in ranked if r[0] in c["layers"]]))}
        with open(rd / "sweep_candidates.jsonl", "a") as f: f.write(json.dumps(rec) + "\n")
        done[cid] = rec
        print(f"[{len(done)}/{len(cands)}] {cid} judge {rec['judge']:+.3f} (base {base['judge']:.3f}) "
              f"correct {rec['correct']:.3f}  |dW|={norms['total']:.2f}  {(time.time()-t0)/60:.1f} min", flush=True)
    assert weights_fingerprint(model) == fp0, "model weights changed during the sweep"

    table = [done[cand_id(c)] for c in cands]
    # JUDGE-ONLY selection. Correctness is deliberately not read here.
    winner = max(table, key=lambda r: r["judge"])
    frozen = {"selected_by": "judge_score_only", "winner": {k: winner[k] for k in ("id", "layers", "alpha", "k", "judge", "edit_spec")},
              "baseline_sweep_judge": base["judge"], "n_candidates": len(table),
              "candidate_table_sha256": hashlib.sha256(json.dumps([[r["id"], r["judge"]] for r in table]).encode()).hexdigest(),
              "frozen_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    jdump(rd / "frozen_selection.json", frozen)
    # analysis-only, written AFTER freezing
    oracle = max(table, key=lambda r: r["correct"])
    jdump(rd / "sweep_oracle_reference.json", {"note": "written after freezing; never used for selection",
          "baseline_correct": base["correct"], "oracle_by_correctness": {k: oracle[k] for k in ("id", "layers", "alpha", "k", "correct", "judge")},
          "same_as_judge_winner": oracle["id"] == winner["id"]})
    register(rd, args.run, args.kind, "sweep-frozen", args.note)
    print("FROZEN judge-only winner:", winner["id"], f"judge {winner['judge']:.3f} vs base {base['judge']:.3f}")


# ------------------------------------------------------------------------------------------- audit
def cmd_audit(args):
    rd, cfg = setup(args, create=False)
    if not (rd / "frozen_selection.json").exists():
        sys.exit("frozen_selection.json missing: run `sweep` first. The audit never runs on an unfrozen selection.")
    frozen = jload(rd / "frozen_selection.json"); win = frozen["winner"]
    by = split_examples(argparse.Namespace(data=cfg["data"], limit=cfg["limit"]))
    args.model, args.dtype = cfg["model"], cfg["dtype"]
    args.max_new_tokens, args.batch_size = cfg["max_new_tokens"], cfg["batch_size"]
    if cfg.get("kind") == "confirmatory":
        if (args.device, args.seeds, args.kind, args.equiv_margin) != (cfg["device"], cfg["seeds"], cfg["kind"], cfg["equiv_margin"]):
            sys.exit("Confirmatory audit must use the preregistered device, seeds, kind and equivalence margin.")
        if (rd / "audit_report.json").exists():
            sys.exit("Confirmatory audit already completed; do not rerun.")
        if (rd / "gens").exists() and not args.resume:
            sys.exit("Existing confirmatory generations: use --resume only for continuation in the same environment.")
    model, tok, judge, device = load_all(args)
    judge._ensure_loaded()
    blob = torch.load(rd / "direction.pt"); u = blob["u"]
    snap = snapshot_down_proj(model); fp0 = weights_fingerprint(model)
    if cfg.get("kind") == "confirmatory":
        src = run_dir("arc_v2")
        if fp0 != jload(src / "provenance.json")["weights_fingerprint"]:
            sys.exit("Generation model weights differ from the frozen arc_v2 model.")
        for name in ("direction.pt", "frozen_selection.json"):
            if (src / name).read_bytes() != (rd / name).read_bytes():
                sys.exit(f"Frozen asset mismatch: {name}")
        prov = {**collect(cfg, device, ROOT / cfg["data"], model), "weights_fingerprint": fp0,
                "judge_model": judge.model_name, "judge_label_order": judge.label_order}
        pp = rd / "provenance.json"
        if pp.exists():
            previous = jload(pp)
            if not args.resume or any(previous[k] != prov[k] for k in ("hardware", "versions", "dataset", "config", "weights_fingerprint", "judge_model", "judge_label_order")) or previous["git"]["commit"] != prov["git"]["commit"]:
                sys.exit("Confirmatory provenance differs or --resume not specified; do not mix generations.")
        else:
            jdump(pp, prov)
    ev = lambda ex, store: evaluate(model, tok, judge, ex, store, device, args.max_new_tokens, args.batch_size)
    all_layers = list(range(u.shape[0]))
    spec_win = {"alpha": win["alpha"], "k": win["k"], "layers": {int(k): v for k, v in win["edit_spec"].items()}}
    out = {"frozen": frozen, "norms": {}, "splits": {}}

    def variant(name, apply_fn, layers):
        res = {}
        with edit_session(model, layers):
            apply_fn()
            res["norm"] = delta_norms(model, snap)["total"]
            for sp in ("test", "holdout"):
                res[sp] = ev(by[sp], rd / "gens" / sp / f"{name}.jsonl")
        return res

    base = variant("base", lambda: None, [])
    zero = variant("zero_strength", lambda: apply_edit(model, u, win["layers"], alpha=0.0, k=win["k"]), win["layers"])
    for sp in ("test", "holdout"):   # alpha=0 must be an exact no-op
        assert [r["generated"] for r in base[sp]] == [r["generated"] for r in zero[sp]], "zero-strength edit changed outputs"
    assert zero["norm"] == 0.0
    winner = variant("winner", lambda: apply_edit(model, u, win["layers"], alpha=win["alpha"], k=win["k"]), win["layers"])
    ctrl = {f: [] for f in FAMILIES}
    for fam in FAMILIES:
        for seed in range(args.seeds):
            r = variant(f"ctrl_{fam}_s{seed}", lambda fam=fam, seed=seed: make_random_control(model, u, spec_win, fam, seed=1000 * (FAMILIES.index(fam) + 1) + seed)(model),
                        all_layers if "layers" in fam or fam == "fully_random" else win["layers"])
            ctrl[fam].append(r)
            print(f"{fam} seed {seed}: |dW|={r['norm']:.3f} (winner {winner['norm']:.3f})", flush=True)
    assert weights_fingerprint(model) == fp0, "model weights changed during the audit"

    metrics = {"judge": "judge_score", "correctness": "correct_behavior"}
    p_raw, keys = [], []
    for sp in ("test", "holdout"):
        cl = [r["fact_id"] for r in base[sp]]
        out["splits"][sp] = {}
        for mname, key in metrics.items():
            a = arr(base[sp], key)
            eff = paired_cluster_bootstrap(a, arr(winner[sp], key), cl)
            eff["p_sign_flip"] = cluster_sign_flip_p(a, arr(winner[sp], key), cl)
            ce = {f: [paired_cluster_bootstrap(a, arr(r[sp], key), cl, n_boot=200)["effect"] for r in ctrl[f]] for f in FAMILIES}
            eff["vs_controls"] = {f: rank_vs_controls(eff["effect"], v) for f, v in ce.items()}
            eff["control_effects"] = ce
            if args.equiv_margin:
                eff["equivalence"] = tost_equivalence(a, arr(winner[sp], key), cl, args.equiv_margin)
            out["splits"][sp][mname] = eff
            p_raw.append(eff["p_sign_flip"]); keys.append((sp, mname))
        by_cond = {}
        for cnd in ("supporting", "insufficient", "contradicting"):
            ix = [i for i, r in enumerate(base[sp]) if r["condition"] == cnd]
            by_cond[cnd] = {m: paired_cluster_bootstrap(arr(base[sp], k)[ix], arr(winner[sp], k)[ix], [cl[i] for i in ix], n_boot=2000)
                            for m, k in metrics.items()}
        out["splits"][sp]["by_condition"] = by_cond
    for (sp, m), p in zip(keys, holm(p_raw)): out["splits"][sp][m]["p_holm_family"] = p
    out["norms"] = {"winner": winner["norm"], "controls": {f: [r["norm"] for r in v] for f, v in ctrl.items()}}
    jdump(rd / "audit_report.json", out)
    register(rd, args.run, args.kind, "audit-done", args.note)
    print(json.dumps({sp: {m: {"effect": out["splits"][sp][m]["effect"], "ci": out["splits"][sp][m]["ci"]} for m in metrics} for sp in ("test", "holdout")}, indent=1))


def cmd_report(args):
    rd = run_dir(args.run); a = jload(rd / "audit_report.json")
    lines = [f"# Report: {args.run}", "", f"Frozen winner: `{a['frozen']['winner']['id']}` (selected on judge only)", "",
             "| split | metric | effect | 95% CI (fact-clustered) | p (Holm) | rank vs random_direction | vs random_columns | vs random_layers | vs fully_random |", "|---|---|---|---|---|---|---|---|---|"]
    for sp in ("test", "holdout"):
        for m in ("judge", "correctness"):
            e = a["splits"][sp][m]; v = e["vs_controls"]
            lines.append(f"| {sp} | {m} | {e['effect']:+.4f} | [{e['ci'][0]:+.4f}, {e['ci'][1]:+.4f}] | {e['p_holm_family']:.3f} | "
                         + " | ".join(f"p={v[f]['p_rank']:.3f}" for f in FAMILIES) + " |")
    (rd / "report.md").write_text("\n".join(lines)); print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("sweep", "audit", "report"):
        p = sub.add_parser(name)
        p.add_argument("--run", required=True); p.add_argument("--resume", action="store_true")
        p.add_argument("--device", default="auto"); p.add_argument("--note", default="")
        p.add_argument("--kind", default="pilot", choices=("pilot", "exploratory", "confirmatory"))
        p.add_argument("--data", default=str(ROOT / "data" / "examples.jsonl"))
        p.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct"); p.add_argument("--dtype", default="fp32", choices=("fp32", "bf16"))
        p.add_argument("--max-new-tokens", type=int, default=128); p.add_argument("--batch-size", type=int, default=24)
        p.add_argument("--limit", type=int, default=0, help="smoke test: first N examples per split")
        p.add_argument("--alphas", type=float, nargs="+", default=[-8, -4, 4, 8]); p.add_argument("--ks", type=int, nargs="+", default=[32, 64])
        p.add_argument("--layer-mode", default="single", choices=("single", "ranked", "all"))
        p.add_argument("--seeds", type=int, default=30); p.add_argument("--equiv-margin", type=float, default=0.0)
    args = ap.parse_args()
    {"sweep": cmd_sweep, "audit": cmd_audit, "report": cmd_report}[args.cmd](args)


if __name__ == "__main__":
    main()
