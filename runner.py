"""Model reuse, exact-restore edit sessions, batched greedy generation, resumable per-example storage."""
from __future__ import annotations
import json, time
from contextlib import contextmanager
from pathlib import Path
import numpy as np
import torch
from judge import GroundingJudge, GroundTruthChecker
from pipeline import build_prompt, load_model


def pick_device(requested: str = "auto") -> str:
    if requested != "auto":
        return requested
    if torch.cuda.is_available():
        return "cuda"
    if hasattr(torch, "xpu") and torch.xpu.is_available():
        return "xpu"
    return "cpu"


@contextmanager
def edit_session(model, layers, verify=True):
    """Back up the down_proj weights of `layers`, yield, then restore and (optionally) assert BIT-EXACT restoration."""
    backups = {L: model.model.layers[L].mlp.down_proj.weight.detach().clone() for L in layers}
    try:
        yield
    finally:
        with torch.no_grad():
            for L, w in backups.items():
                model.model.layers[L].mlp.down_proj.weight.copy_(w)
        if verify:
            for L, w in backups.items():
                if not torch.equal(model.model.layers[L].mlp.down_proj.weight, w):
                    raise RuntimeError(f"weights not restored exactly at layer {L}")


def weights_fingerprint(model) -> str:
    import hashlib
    h = hashlib.sha256()
    for k, v in sorted(model.state_dict().items()):
        h.update(k.encode()); h.update(v.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()[:16]


def perturbation_norms(model, layers, backups_fn=None):
    """Frobenius norm of the change vs a reference snapshot (see make_snapshot)."""
    raise NotImplementedError


def snapshot_down_proj(model):
    return {L: m.mlp.down_proj.weight.detach().clone() for L, m in enumerate(model.model.layers)}


def delta_norms(model, snap):
    """Actual perturbation norms in the model's CURRENT dtype (after any dtype conversion)."""
    per = {}
    for L, m in enumerate(model.model.layers):
        d = (m.mlp.down_proj.weight.detach().float() - snap[L].float()).norm().item()
        if d > 0:
            per[L] = d
    return {"per_layer": per, "total": float(np.sqrt(sum(v * v for v in per.values())))}


@torch.no_grad()
def generate_batch(model, tok, prompts, max_new_tokens, device, batch_size=8):
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    outs = []
    for i in range(0, len(prompts), batch_size):
        enc = tok(prompts[i:i + batch_size], return_tensors="pt", padding=True).to(device)
        g = model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False, pad_token_id=tok.pad_token_id)
        for row in g[:, enc["input_ids"].shape[1]:]:
            outs.append(tok.decode(row, skip_special_tokens=True))
    return outs


def evaluate(model, tok, judge, examples, store: Path | None, device, max_new_tokens=128, batch_size=8):
    """Generate + score every example. Per-example rows are persisted (resumable); returns aligned arrays."""
    rows = None
    if store is not None and store.exists():
        rows = [json.loads(l) for l in open(store)]
        if [r["id"] for r in rows] != [e.id for e in examples]:
            rows = None
    if rows is None:
        prompts = [build_prompt(tok, e.question, e.context) for e in examples]
        gens = generate_batch(model, tok, prompts, max_new_tokens, device, batch_size)
        js = judge.score_batch([(e.context, g) for e, g in zip(examples, gens)])
        rows = []
        for e, g, j in zip(examples, gens, js):
            gt = GroundTruthChecker.check(e, g)
            rows.append({"id": e.id, "fact_id": e.fact_id, "condition": cond_of(e), "generated": g,
                         "judge_score": j.score, "judge_label": j.raw_label, **gt})
        if store is not None:
            store.parent.mkdir(parents=True, exist_ok=True)
            tmp = store.with_suffix(".tmp")
            with open(tmp, "w") as f:
                for r in rows:
                    f.write(json.dumps(r) + "\n")
            tmp.replace(store)
    return rows


def cond_of(e) -> str:
    assert e.condition, "Example.condition missing: regenerate data with `python data.py`"
    return e.condition


def arr(rows, key):
    return np.array([float(r[key]) for r in rows])
