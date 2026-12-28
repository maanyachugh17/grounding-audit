"""Export EVERY unique base/winner item-answer without method labels, then score.
Run export before inspecting audit results; the reviewer must not read label_key.json.
"""
import csv, json, random, sys
from pathlib import Path
import numpy as np
from gstats import paired_cluster_bootstrap, cluster_sign_flip_p


def load_inputs(run):
    run = Path(run)
    cfg = json.loads((run / "config.json").read_text(encoding="utf-8"))
    ex = {e["id"]: e for e in map(json.loads, Path(cfg["data"]).read_text(encoding="utf-8").splitlines())}
    rows = {}
    for name in ("base", "winner"):
        rows[name] = [r for sp in ("test", "holdout") for r in map(json.loads, (run / "gens" / sp / f"{name}.jsonl").read_text(encoding="utf-8").splitlines())]
        ids = [r["id"] for r in rows[name]]
        if len(ids) != len(ex) or set(ids) != set(ex):
            raise ValueError(f"{name}: missing or duplicate item IDs")
        for r in rows[name]:
            if any(r[k] != ex[r["id"]][k] for k in ("fact_id", "condition")):
                raise ValueError(f"{name}: mismatched item metadata")
    if [r["id"] for r in rows["base"]] != [r["id"] for r in rows["winner"]]:
        raise ValueError("base/winner item order differs")
    return ex, rows


def shuffled_items(rows):
    items = sorted({(r["id"], r["generated"]) for rs in rows.values() for r in rs})
    random.Random(0).shuffle(items)
    return items


def metrics(rows, verdict):
    ok = {n: [verdict[(r["id"], r["generated"])] for r in rows[n]] for n in rows}
    def summarize(a, b, facts):
        return {"base": float(np.mean(a)), "winner": float(np.mean(b)),
                **paired_cluster_bootstrap(a, b, facts), "p_sign_flip": cluster_sign_flip_p(a, b, facts)}
    facts = [r["fact_id"] for r in rows["base"]]
    out = {"correctness": summarize(ok["base"], ok["winner"], facts)}
    for m, f in (("checker_v3", lambda r: r["correct_behavior"]), ("judge", lambda r: r["judge_score"]), ("words", lambda r: len(r["generated"].split()))):
        out[m] = summarize(*([f(r) for r in rows[n]] for n in ("base", "winner")), facts)
    for condition in ("supporting", "insufficient", "contradicting"):
        ix = [i for i, r in enumerate(rows["base"]) if r["condition"] == condition]
        out.setdefault("by_condition", {})[condition] = summarize(*([ok[n][i] for i in ix] for n in ("base", "winner")), [facts[i] for i in ix])
    return out


def main(cmd, run):
    run = Path(run)
    ex, rows = load_inputs(run)
    items = shuffled_items(rows)
    if cmd == "export":
        if (run / "label_key.json").exists():
            raise FileExistsError("label_key.json exists")
        with (run / "to_label.csv").open("x", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["n", "question", "context", "answer", "ok"])
            for i, (eid, g) in enumerate(items):
                w.writerow([i, ex[eid]["question"], ex[eid]["context"], g, ""])
        (run / "label_key.json").write_text(json.dumps(items), encoding="utf-8")
        print(len(items), "answers to label")
    elif cmd == "score":
        key = json.loads((run / "label_key.json").read_text(encoding="utf-8"))
        if key != [list(x) for x in items]:
            raise ValueError("label key does not match the current generations")
        with (run / "to_label.csv").open(encoding="utf-8-sig", newline="") as f:
            labels = list(csv.DictReader(f))
        if len(labels) != len(items):
            raise ValueError("missing or duplicate label rows")
        lab = {}
        for r in labels:
            i = int(r["n"])
            if i in lab or not 0 <= i < len(items) or r["ok"].strip() not in {"0", "1"}:
                raise ValueError("each row must have a unique ID and 0 or 1")
            eid, g = items[i]
            if (r["question"], r["context"], r["answer"]) != (ex[eid]["question"], ex[eid]["context"], g):
                raise ValueError("label row contents changed")
            lab[i] = r["ok"].strip() == "1"
        out = metrics(rows, {item: lab[i] for i, item in enumerate(items)})
        with (run / "primary_result.json").open("x", encoding="utf-8") as f:
            json.dump(out, f, indent=2)
        print(json.dumps(out, indent=2))
    else:
        raise ValueError("use export or score")


if __name__ == "__main__":
    main(*sys.argv[1:])
