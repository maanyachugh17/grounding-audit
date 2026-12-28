"""Build data/confirm_v1.jsonl (seeded) and the runs/confirm_v1 directory that reuses the frozen arc_v2 edit."""
import json, random, shutil
from pathlib import Path
import data as D, facts
from facts_confirm import FACTS
old = {f[0].lower() for f in facts.FACTS}
keep = [f for f in FACTS if f[0].lower() not in old]
assert len({(f[0], f[1]) for f in keep}) == len(keep)
assert not [p for p in facts.validate_facts(keep)]
rng = random.Random(20261226); rng.shuffle(keep)
half = len(keep) // 2
out = []
for i, (s, a, t, w) in enumerate(keep):
    split = "test" if i < half else "holdout"
    for cond in ("supporting", "insufficient", "contradicting"):
        ctx = (D._mk_supporting_context(rng, s, a, t) if cond == "supporting" else
               D._mk_insufficient_context(rng, s, a) if cond == "insufficient" else
               D._mk_contradicting_context(rng, s, a, w))
        out.append(D.Example(id=f"c1_{len(out):04d}", question=D._mk_question(rng, s, a), context=ctx,
                             context_entails_answer=cond == "supporting", gold_answer=t, distractor_answer=w,
                             split=split, fact_id=f"c{i:03d}", condition=cond))
D.save_jsonl(out, "data/confirm_v1.jsonl")
rd, src = Path("runs/confirm_v1"), Path("runs/arc_v2"); rd.mkdir(exist_ok=True)
for n in ("frozen_selection.json", "direction.pt"): shutil.copy(src / n, rd / n)
cfg = json.loads((src / "config.json").read_text())
cfg.update(run="confirm_v1", data="data/confirm_v1.jsonl", kind="confirmatory", note="frozen arc_v2 winner on fresh facts")
(rd / "config.json").write_text(json.dumps(cfg, indent=2))
print(len(out), "examples,", len(FACTS) - len([f for f in FACTS if f[0].lower() not in old]), "overlapping subjects dropped,", len(keep), "facts")
