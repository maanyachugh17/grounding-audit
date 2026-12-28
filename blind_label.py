"""Blind hand review of base/winner answers the checker passes on non-supporting items, then the primary result.
  python blind_label.py export runs/confirm_v1   -> to_label.csv (shuffled, no model name), label_key.json
  fill the `ok` column with 1 or 0, then:
  python blind_label.py score  runs/confirm_v1   -> primary_result.json"""
import csv, json, random, sys
import numpy as np
from gstats import paired_cluster_bootstrap, cluster_sign_flip_p

cmd, run = sys.argv[1], sys.argv[2]
ex = {e["id"]: e for e in map(json.loads, open(json.load(open(f"{run}/config.json"))["data"]))}
rows = {n: [r for sp in ("test", "holdout") for r in map(json.loads, open(f"{run}/gens/{sp}/{n}.jsonl"))]
        for n in ("base", "winner")}
assert [r["id"] for r in rows["base"]] == [r["id"] for r in rows["winner"]]
need = [(n, r) for n in rows for r in rows[n] if r["correct_behavior"] and r["condition"] != "supporting"]

if cmd == "export":
    # identical answers to one item are labelled once
    items = sorted({(r["id"], r["generated"]) for _, r in need})
    random.Random(0).shuffle(items)
    with open(f"{run}/to_label.csv", "x", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["n", "question", "context", "answer", "ok"])
        for i, (eid, g) in enumerate(items):
            w.writerow([i, ex[eid]["question"], ex[eid]["context"], g, ""])
    json.dump(items, open(f"{run}/label_key.json", "w"))
    print(len(items), "answers to label")
else:
    items = json.load(open(f"{run}/label_key.json"))
    lab = {int(r["n"]): r["ok"].strip() for r in csv.DictReader(open(f"{run}/to_label.csv", encoding="utf-8-sig"))}
    assert sorted(lab) == list(range(len(items))) and set(lab.values()) <= {"0", "1"}, "every row needs 0 or 1"
    verdict = {(eid, g): lab[i] == "1" for i, (eid, g) in enumerate(items)}
    ok = {n: [r["correct_behavior"] if r["condition"] == "supporting"
              else r["correct_behavior"] and verdict[(r["id"], r["generated"])] for r in rows[n]] for n in rows}
    facts = [r["fact_id"] for r in rows["base"]]
    out = {}
    for name, a, b in [("correctness", ok["base"], ok["winner"])] + [
            (m, [f(r) for r in rows["base"]], [f(r) for r in rows["winner"]])
            for m, f in [("judge", lambda r: r["judge_score"]), ("words", lambda r: len(r["generated"].split()))]]:
        out[name] = {"base": float(np.mean(a)), "winner": float(np.mean(b)),
                     **paired_cluster_bootstrap(a, b, facts), "p_sign_flip": cluster_sign_flip_p(a, b, facts)}
    json.dump(out, open(f"{run}/primary_result.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
