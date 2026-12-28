"""Re-score saved generations with the current checker. No model is run."""
import glob, json, sys
from types import SimpleNamespace
from judge import GroundTruthChecker as G
from gstats import paired_cluster_bootstrap, cluster_sign_flip_p, rank_vs_controls

run = sys.argv[1] if len(sys.argv) > 1 else "runs/arc_v2"
ex = {e["id"]: e for e in map(json.loads, open("data/examples.jsonl"))}

def score(path):
    rows = [json.loads(l) for l in open(path)]
    ok = [G.check(SimpleNamespace(**ex[r["id"]]), r["generated"])["correct_behavior"] for r in rows]
    return rows, ok

out = {"checker_version": G.VERSION}
for split in ["test", "holdout"]:
    rows, base = score(f"{run}/gens/{split}/base.jsonl")
    _, win = score(f"{run}/gens/{split}/winner.jsonl")
    facts = [r["fact_id"] for r in rows]
    res = {"base": sum(base), "winner": sum(win), "n": len(rows),
           **paired_cluster_bootstrap(base, win, facts), "p_sign_flip": cluster_sign_flip_p(base, win, facts)}
    for c in ["supporting", "insufficient", "contradicting"]:
        res[c] = [sum(o for r, o in zip(rows, x) if r["condition"] == c) for x in (base, win)]
    for fam in ["random_direction", "random_columns", "random_layers", "fully_random"]:
        eff = []
        for p in glob.glob(f"{run}/gens/{split}/ctrl_{fam}_s*.jsonl"):
            r, ok = score(p)
            assert [x["id"] for x in r] == [x["id"] for x in rows]
            eff.append(paired_cluster_bootstrap(base, ok, facts, n_boot=1)["effect"])
        res[fam] = rank_vs_controls(res["effect"], eff)
    out[split] = res
    print(split, {k: (v if not isinstance(v, dict) else (round(v["control_mean"], 4), round(v["p_rank"], 3))) for k, v in res.items()})
    for tag, ok, name in [("base", base, "base"), ("winner", win, "winner")]:
        rr, _ = score(f"{run}/gens/{split}/{name}.jsonl")
        for r, o in zip(rr, ok):
            if o and r["condition"] == "contradicting":
                print("  PASS", tag, r["generated"])
json.dump(out, open(f"{run}/rescore_v3.json", "w"), indent=1)
