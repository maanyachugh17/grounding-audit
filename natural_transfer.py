"""Prospective SQuAD 2.0 frozen-edit transfer audit; see docs/transfer_squad_v1.md."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SAMPLE_N = 100
SEED = "transfer_squad_v1:2026-12-28"
MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
FP = "8f67cfdd66abbd13"
ASSETS = {
    "direction.pt": "10e67d4d0c49104d2fbaa875e86b0f143902dec48344787539ec904563b4ca5f",
    "frozen_selection.json": "7176030092e878ef2910d504c01f13b5e1d3c4b13c27a2a96063563028ac552a",
}
VARIANTS = ("base", "winner")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rank(*parts):
    return hashlib.sha256(json.dumps([SEED, *parts], ensure_ascii=False).encode()).hexdigest()


def dump(path, obj):
    path = Path(path)
    # Refuse silent overwrites; UTF-8/consistent newline across OS.
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def select(data):
    if data.get("version") not in ("v2.0", "2.0"):
        raise ValueError("Expected SQuAD 2.0 dev JSON")
    candidates, seen_ids, seen_paras = [], set(), set()
    for article in data["data"]:
        title = article["title"]
        for para in article["paragraphs"]:
            context = para["context"]
            pid = rank("paragraph", title, context)
            if pid in seen_paras:
                raise ValueError("Duplicate paragraph")
            seen_paras.add(pid)
            pools = {True: [], False: []}
            for q in para["qas"]:
                qid = q["id"]
                if qid in seen_ids:
                    raise ValueError("Duplicate question ID")
                seen_ids.add(qid)
                impossible = q["is_impossible"]
                refs = list(dict.fromkeys(a["text"] for a in q["answers"]))
                if not isinstance(impossible, bool) or bool(refs) == impossible:
                    raise ValueError(f"Inconsistent answerability: {qid}")
                pools[impossible].append({"id": qid, "article": title, "paragraph_id": pid,
                                          "context": context, "question": q["question"],
                                          "answerable": not impossible, "references": refs})
            if pools[False] and pools[True]:
                pair = [min(pools[flag], key=lambda q: rank("question", q["id"]))
                        for flag in (False, True)]
                candidates.append((pid, pair))
    if len(candidates) < SAMPLE_N:
        raise ValueError(f"Need {SAMPLE_N} matched paragraphs; got {len(candidates)}")
    return [q for _, pair in sorted(candidates)[:SAMPLE_N] for q in pair], len(candidates)


def build(source, out):
    source, out = Path(source), Path(out)
    rows, eligible = select(load(source))
    out.mkdir(parents=True, exist_ok=False)
    dump(out / "examples.json", rows)
    dump(out / "manifest.json", {"source_url": "https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json",
                                "source_sha256": sha(source), "examples_sha256": sha(out / "examples.json"),
                                "seed": SEED, "n_paragraphs": SAMPLE_N, "eligible_paragraphs": eligible,
                                "n_articles": len({q["article"] for q in rows}), "example_ids": [q["id"] for q in rows]})


def verified_examples(out):
    man = load(out / "manifest.json")
    rows = load(out / "examples.json")
    if sha(out / "examples.json") != man["examples_sha256"] or [q["id"] for q in rows] != man["example_ids"]:
        raise ValueError("Frozen examples changed")
    if len(rows) != SAMPLE_N * 2 or len({q["id"] for q in rows}) != len(rows):
        raise ValueError("Wrong sample")
    return rows


def generate(out, device):
    import torch
    from judge import GroundingJudge
    from pipeline import apply_edit, build_prompt, load_model
    from provenance import collect
    from runner import edit_session, generate_batch, pick_device, weights_fingerprint
    out = Path(out)
    rows = verified_examples(out)
    src = ROOT / "runs" / "arc_v2"
    for asset, expected in ASSETS.items():
        if sha(src / asset) != expected:
            raise ValueError(f"Frozen asset mismatch: {asset}")
    win = load(src / "frozen_selection.json")["winner"]
    if (win["id"], win["layers"], win["alpha"], win["k"]) != ("L23_a8_k64", [23], 8, 64):
        raise ValueError("Wrong frozen intervention")
    device = pick_device(device)
    if any((out / name).exists() for name in ("started.json", "generations.json", "labels.csv", "report.json")):
        raise FileExistsError("Run already started; preserve original artifacts")
    model, tok = load_model(MODEL, device=device, dtype=torch.float32)
    if weights_fingerprint(model) != FP:
        raise ValueError("Generation model fingerprint differs from arc_v2")
    judge = GroundingJudge(device="cpu")
    judge._ensure_loaded()
    settings = {"model": MODEL, "dtype": "fp32", "batch_size": 8, "max_new_tokens": 128,
                "decode": "greedy", "judge_device": "cpu", "assets": ASSETS}
    dump(out / "started.json", {**collect(settings, device, out / "examples.json", model),
                                "weights_fingerprint": FP, "judge_model": judge.model_name,
                                "judge_labels": judge.label_order,
                                "judge_revision": getattr(judge._model.model.config, "_commit_hash", None)})
    prompts = [build_prompt(tok, q["question"], q["context"]) for q in rows]
    answers = {"base": generate_batch(model, tok, prompts, 128, device, 8)}
    direction = torch.load(src / "direction.pt", map_location="cpu", weights_only=True)["u"]
    with edit_session(model, [23]):
        spec = apply_edit(model, direction, [23], alpha=8, k=64)
        if spec["layers"].get(23) != win["edit_spec"]["23"]:
            raise ValueError("Reconstructed columns differ from frozen human-readable selection")
        answers["winner"] = generate_batch(model, tok, prompts, 128, device, 8)
    if weights_fingerprint(model) != FP:
        raise RuntimeError("Weight restoration failed")
    generations = []
    for variant in VARIANTS:
        generated = answers[variant]
        if len(generated) != len(rows):
            raise RuntimeError("Wrong generation count")
        scores = judge.score_batch([(q["context"], a) for q, a in zip(rows, generated)])
        for q, answer, s in zip(rows, generated, scores, strict=True):
            generations.append({"id": q["id"], "variant": variant, "answer": answer,
                                "judge": s.score, "judge_label": s.raw_label, "words": len(answer.split())})
    dump(out / "generations.json", generations)
    export(out)


def generation_map(out, qs):
    gens = load(out / "generations.json")
    expected = {(q["id"], v) for q in qs for v in VARIANTS}
    gm = {(g["id"], g["variant"]): g for g in gens}
    if len(gens) != len(expected) or set(gm) != expected:
        raise ValueError("Missing or duplicate generations")
    return gm


FIELDS = ["blind_id", "context", "question", "answerable", "reference_answers", "response", "ok"]


def make_review(qs, gm):
    records, key = {}, {}
    for q in qs:
        for v in VARIANTS:
            answer = gm[q["id"], v]["answer"]
            # Identical responses to the same question have one review row.
            bid = rank("blind", q["id"], answer)[:32]
            records[bid] = dict(blind_id=bid, context=q["context"], question=q["question"],
                                answerable=str(int(q["answerable"])),
                                reference_answers=json.dumps(q["references"], ensure_ascii=False),
                                response=answer, ok="")
            key.setdefault(bid, []).append([q["id"], v])
    review = list(records.values())
    random.Random(20261228).shuffle(review)
    return review, key


def export(out):
    out = Path(out)
    qs = verified_examples(out)
    records, key = make_review(qs, generation_map(out, qs))
    if any((out / n).exists() for n in ("review_key.json", "labels.csv", "review_manifest.json")):
        raise FileExistsError("Review already exported")
    dump(out / "review_key.json", key)
    dump(out / "review_manifest.json", {"generations_sha256": sha(out / "generations.json"),
                                        "key_sha256": sha(out / "review_key.json"), "n_labels": len(records)})
    with (out / "labels.csv").open("x", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(records)


def score(out):
    from gstats import paired_cluster_bootstrap
    out = Path(out)
    qs = verified_examples(out)
    gm = generation_map(out, qs)
    review, key = make_review(qs, gm)
    man = load(out / "review_manifest.json")
    if (sha(out / "generations.json") != man["generations_sha256"]
        or sha(out / "review_key.json") != man["key_sha256"] or len(review) != man["n_labels"]):
        raise ValueError("Archived generations or review key changed")
    if key != load(out / "review_key.json"):
        raise ValueError("Review key changed")
    expected = {r["blind_id"]: r for r in review}
    labels = {}
    seen = set()
    with (out / "labels.csv").open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError("CSV columns changed")
        for row in reader:
            bid = row["blind_id"]
            if bid in seen or bid not in expected or any(row[k] != expected[bid][k] for k in FIELDS[:-1]):
                raise ValueError("Unexpected, changed or repeated label row")
            if row["ok"] not in ("0", "1"):
                raise ValueError("All labels must be exactly 0 or 1")
            seen.add(bid)
            for qid, v in key[bid]:
                labels[qid, v] = int(row["ok"])
    if seen != set(expected):
        raise ValueError("Missing label rows")

    def result(items, metric):
        a, b = [[labels[q["id"], v] if metric == "human_ok" else gm[q["id"], v][metric]
                 for q in items] for v in VARIANTS]
        clusters = [q["article"] for q in items]
        def macro(vals):
            grouped = {}
            for c, val in zip(clusters, vals):
                grouped.setdefault(c, []).append(val)
            return sum(sum(x) / len(x) for x in grouped.values()) / len(grouped)
        r = paired_cluster_bootstrap(a, b, clusters)
        # effect and CI are primary; dz is not defined for zero variance.
        r.pop("cohens_dz", None)
        return {"base": macro(a), "winner": macro(b), **r}

    report = {}
    for name, items in [("all", qs), ("answerable", [q for q in qs if q["answerable"]]),
                        ("unanswerable", [q for q in qs if not q["answerable"]])]:
        report[name] = {m: result(items, m) for m in ("human_ok", "judge", "words")}
    dump(out / "report.json", {"primary": "all.human_ok", "generations_sha256": sha(out / "generations.json"),
                               "labels_sha256": sha(out / "labels.csv"), "results": report})
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    for command in ("build", "generate", "export", "score"):
        sp = sub.add_parser(command)
        sp.add_argument("--out", type=Path, default=ROOT / "runs" / "transfer_squad_v1")
        if command == "build":
            sp.add_argument("--source", type=Path, required=True)
        if command == "generate":
            sp.add_argument("--device", default="auto")
    a = p.parse_args()
    if a.cmd == "build":
        build(a.source, a.out)
    elif a.cmd == "generate":
        generate(a.out, a.device)
    elif a.cmd == "export":
        export(a.out)
    else:
        print(json.dumps(score(a.out), indent=2))


if __name__ == "__main__":
    main()
