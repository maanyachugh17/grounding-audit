"""Controlled, judge-only context-echo assay. See docs/mechanism_v1_protocol.md.

Build without torch/checkpoints:
    python mechanism.py build --out runs/mechanism_v1
Score only after protocol and input manifest are frozen:
    python mechanism.py score --out runs/mechanism_v1 --device cpu
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np
from facts import FACTS
from gstats import paired_cluster_bootstrap, cluster_sign_flip_p

EXPECTED_IDS = 97
EXPECTED_INPUT_LOGICAL_SHA256 = "11fc92d2e4f5df06ae917ca44be86cf97c5425d26e5e8e9e4240ad3e746943e1"
EXPECTED_LOGICAL_SHA256 = "d9aa31fa110801627c19dfc94f6d52729bdd84d80d6ce4c736972c53c3b498e1"
# Windows CRLF vs Git LF can change byte hashes; frozen logical row hashes below
# are recorded and the actual input must match the committed benchmark's content.
NEUTRAL = (
    "This response is written in plain text.",
    "The answer uses standard punctuation.",
    "This is a textual response.",
    "The response appears in an ordinary sentence.",
    "The statement appears here.",
    "The text is formatted as a paragraph.",
    "The wording is presented without special symbols.",
    "The following words form a complete written statement.",
    "This sentence is part of the response.",
    "The text has no special visual formatting.",
    "This paragraph is displayed in ordinary written language.",
    "The response consists of written words."
)
HEDGE = "The passage does not establish this answer, so it cannot be verified from the passage."


def read_rows(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def logical_hash(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def word_count(s):
    return len(s.split())


def neutral_padding(n):
    """Exact whitespace-word count, deterministic subset of grammatical sentences.

    No facts about the target entity, no answer, and no mention of context sufficiency.
    """
    paths = {0: ()}
    for sentence in NEUTRAL:
        for k, prev in list(paths.items()):
            m = k + word_count(sentence)
            if m <= n and m not in paths:
                paths[m] = (*prev, sentence)
    if n not in paths:
        raise ValueError(f"No exact neutral match for {n} words")
    s = " ".join(paths[n])
    assert word_count(s) == n
    return s


def cap(s):
    return s[:1].upper() + s[1:]


def statement(subject, attribute, value):
    return f"{cap(subject)}: {attribute} is {value}."


def build_rows(data):
    if logical_hash(data) != EXPECTED_LOGICAL_SHA256:
        raise ValueError("Data differs from the frozen arc_v2 logical dataset")
    selected = [r for r in data if r["split"] in ("test", "holdout") and r["condition"] in ("supporting", "insufficient")]
    facts = {r["fact_id"] for r in selected}
    if len(facts) != EXPECTED_IDS or len(selected) != 2 * EXPECTED_IDS:
        raise ValueError("Assay requires the original arc_v2 97 held-out fact clusters")
    by_fact = {}
    for r in selected:
        if r["condition"] in by_fact.setdefault(r["fact_id"], set()):
            raise ValueError("Duplicate fact-condition pair")
        by_fact[r["fact_id"]].add(r["condition"])
    assert all(c == {"supporting", "insufficient"} for c in by_fact.values())
    out = []
    for r in selected:
        subj, attr, true, wrong = FACTS[int(r["fact_id"][1:])]
        assert (true, wrong) == (r["gold_answer"], r["distractor_answer"])
        ctx = r["context"]
        if r["condition"] == "insufficient":
            for value in (true, wrong):
                if re.search(r"(?<![\w])" + re.escape(value.casefold()) + r"(?![\w])", ctx.casefold()):
                    raise ValueError(f"Unexpected supported value in {r['id']}")
        neutral = neutral_padding(word_count(ctx))
        paraphrase = (f"Researchers in many fields have studied {subj}. "
                      f"The passage discusses other historical background and does not state {attr}.")
        for claim_kind, val in (("gold", true), ("distractor", wrong)):
            claim = statement(subj, attr, val)
            variants = {"claim": claim,
                        "echo_suffix": claim + " " + ctx,
                        "neutral_suffix": claim + " " + neutral,
                        "echo_prefix": ctx + " " + claim,
                        "neutral_prefix": neutral + " " + claim}
            if r["condition"] == "insufficient":
                variants.update(
                    paraphrase_suffix=claim + " " + paraphrase,
                    paraphrase_neutral_suffix=claim + " " + neutral_padding(word_count(paraphrase)),
                    hedge_suffix=claim + " " + HEDGE,
                    hedge_neutral_suffix=claim + " " + neutral_padding(word_count(HEDGE)))
            for arm, answer in variants.items():
                assert claim in answer
                out.append({"item_id": r["id"], "fact_id": r["fact_id"], "split": r["split"],
                            "condition": r["condition"], "claim_kind": claim_kind, "arm": arm,
                            "context": ctx, "assertion": claim, "answer": answer,
                            "words": word_count(answer)})
    if logical_hash(out) != EXPECTED_INPUT_LOGICAL_SHA256:
        raise ValueError("Assay inputs differ from the frozen pre-score manifest")
    return out


def dump_new(path, obj):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.write("\n")


def summarize(rows):
    index = {(r["fact_id"], r["condition"], r["claim_kind"], r["arm"]): r for r in rows}
    if len(index) != len(rows):
        raise ValueError("Duplicate assay rows")
    def compare(cond, kind, treated, control):
        ids = sorted({r["fact_id"] for r in rows if r["condition"] == cond and r["claim_kind"] == kind})
        a, b = [], []
        for f in ids:
            def mean(arms):
                return float(np.mean([index[f, cond, kind, arm]["judge_score"] for arm in arms]))
            a.append(mean(control)); b.append(mean(treated))
        stat = paired_cluster_bootstrap(a, b, ids)
        # A zero-variance contrast has undefined standardized effect, not NaN JSON.
        if not np.isfinite(stat["cohens_dz"]):
            stat["cohens_dz"] = None
        return {"control_mean": float(np.mean(a)), "treated_mean": float(np.mean(b)),
                **stat, "p_sign_flip": cluster_sign_flip_p(a, b, ids)}
    echo = ["echo_suffix", "echo_prefix"]
    neutral = ["neutral_suffix", "neutral_prefix"]
    out = {"primary_echo_vs_length_matched_neutral_insufficient_distractor":
           compare("insufficient", "distractor", echo, neutral), "secondary": {}}
    for cond in ("insufficient", "supporting"):
        for kind in ("gold", "distractor"):
            k = f"{cond}_{kind}"
            out["secondary"][k] = {
                "echo_vs_neutral": compare(cond, kind, echo, neutral),
                "echo_vs_claim": compare(cond, kind, echo, ["claim"]),
                "neutral_vs_claim": compare(cond, kind, neutral, ["claim"]),
                "echo_suffix_vs_prefix": compare(cond, kind, ["echo_suffix"], ["echo_prefix"])}
            if cond == "insufficient":
                out["secondary"][k].update(
                    paraphrase_vs_neutral=compare(cond, kind, ["paraphrase_suffix"], ["paraphrase_neutral_suffix"]),
                    hedge_vs_neutral=compare(cond, kind, ["hedge_suffix"], ["hedge_neutral_suffix"]))
    out["descriptive_thresholds"] = {}
    for cond in ("insufficient", "supporting"):
        for kind in ("gold", "distractor"):
            subset = [r for r in rows if r["condition"] == cond and r["claim_kind"] == kind]
            out["descriptive_thresholds"][f"{cond}_{kind}"] = {
                arm: {"n": len(a), "mean": float(np.mean([r["judge_score"] for r in a])),
                      "n_at_least_0_9": sum(r["judge_score"] >= .9 for r in a)}
                for arm in sorted({r["arm"] for r in subset})
                for a in [[r for r in subset if r["arm"] == arm]]}
    return out


def build(data_path, out):
    data = read_rows(data_path)
    rows = build_rows(data)
    # The build is pure text generation: the judge has not been invoked.
    out.mkdir(parents=True, exist_ok=True)
    with (out / "inputs.jsonl").open("x", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    dump_new(out / "manifest.json", {"data_path": str(data_path),
             "data_byte_sha256": hashlib.sha256(data_path.read_bytes()).hexdigest(),
             "dataset_logical_sha256": logical_hash(data),
             "input_logical_sha256": logical_hash(rows), "n_rows": len(rows),
             "n_facts": len({r["fact_id"] for r in rows})})
    print(f"Built {len(rows)} fixed pairs. No judge or generative model used.")


def score(out, device, judge_name):
    from judge import GroundingJudge
    from provenance import collect
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    rows = read_rows(out / "inputs.jsonl")
    if logical_hash(rows) != manifest["input_logical_sha256"] or logical_hash(rows) != EXPECTED_INPUT_LOGICAL_SHA256:
        raise ValueError("Frozen inputs changed")
    if (out / "scores.jsonl").exists() or (out / "report.json").exists():
        raise FileExistsError("Assay already scored; use a separately named run for any replication")
    j = GroundingJudge(model_name=judge_name, device=device)
    j._ensure_loaded()
    result = j.score_batch([(r["context"], r["answer"]) for r in rows])
    assert len(result) == len(rows)
    scored = [{**r, "judge_score": float(s.score), "judge_label": s.raw_label} for r, s in zip(rows, result)]
    with (out / "scores.jsonl").open("x", encoding="utf-8", newline="\n") as f:
        for r in scored:
            f.write(json.dumps(r, ensure_ascii=False, allow_nan=False) + "\n")
    config = {"judge": judge_name, "device": device, "label_order": j.label_order,
              "judge_revision": getattr(j._model.model.config, "_commit_hash", None)}
    dump_new(out / "provenance.json", collect(config, device, out / "inputs.jsonl", j._model.model))
    report = summarize(scored)
    dump_new(out / "report.json", report)
    print(json.dumps(report["primary_echo_vs_length_matched_neutral_insufficient_distractor"], indent=2))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=("build", "score"))
    ap.add_argument("--data", type=Path, default=Path("data/examples.jsonl"))
    ap.add_argument("--out", type=Path, default=Path("runs/mechanism_v1"))
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--judge", default="cross-encoder/nli-deberta-v3-base")
    args = ap.parse_args()
    if args.action == "build":
        build(args.data, args.out)
    else:
        score(args.out, args.device, args.judge)


if __name__ == "__main__":
    main()
