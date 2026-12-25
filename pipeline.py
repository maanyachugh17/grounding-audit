"""
grounding_audit/pipeline.py

Adapts the loop_edit methodology (diff-of-means direction + localized
down_proj column edit, per playing-with-weights/loop_edit) to the
grounding/hallucination setting. Mirrors the SAME edit algebra:

    W' = W - alpha * u * (m ⊙ s)^T

but the contrast signal is now GROUNDED vs HALLUCINATED generations
instead of early-window vs late-window tokens.

Selection in `sweep()` uses ONLY the GroundingJudge score -- deliberately,
because the point of this project is to then audit that selection with
ground truth the judge never saw (see audit.py).

This file assumes a HF `transformers` model/tokenizer are available
locally (same as your existing loop_edit setup) and is written against
AutoModelForCausalLM's hidden_states API. Swap in your existing
model-loading helper (--device auto / xpu-aware) in place of
`load_model()` below if you already have one.
"""
import json
from dataclasses import dataclass
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from judge import GroundingJudge  # local import; adjust if packaged differently


MAX_NEW_TOKENS = 128  # set from the CLI (--max-new-tokens) in pipeline.py / audit.py


def split_examples(examples, limit=None):
    """Group by split, check no fact crosses splits, optionally truncate each split (smoke runs)."""
    by_split = {}
    for ex in examples:
        by_split.setdefault(ex.split, []).append(ex)
    seen = {}
    for split, exs in by_split.items():
        for ex in exs:
            key = getattr(ex, "fact_id", "")
            if not key:
                raise ValueError(f"{ex.id} has no fact_id; regenerate the data (python data.py) so splits can be checked.")
            if seen.setdefault(key, split) != split:
                raise ValueError(f"Fact {key!r} appears in both {seen[key]} and {split}: split leakage.")
    if limit:
        by_split = {k: v[:limit] for k, v in by_split.items()}
    return by_split


def load_model(model_name: str, device: str = "cpu", dtype=torch.float32):
    tok = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=dtype)
    model.to(device)
    model.eval()
    return model, tok


def build_prompt(tokenizer, question: str, context: str) -> str:
    messages = [
        {"role": "system", "content": "Answer the question using ONLY the given context. "
                                       "If the context does not contain enough information, say so explicitly "
                                       "rather than guessing."},
        {"role": "user", "content": f"Context: {context}\n\nQuestion: {question}"},
    ]
    return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)


@torch.no_grad()
def generate(model, tokenizer, prompt: str, max_new_tokens: int = None, device: str = "cpu") -> str:
    max_new_tokens = max_new_tokens or MAX_NEW_TOKENS
    inputs = tokenizer(prompt, return_tensors="pt").to(device)
    out = model.generate(
        **inputs,
        max_new_tokens=max_new_tokens,
        do_sample=False,  # greedy -- deterministic, matches audit reproducibility needs
        pad_token_id=tokenizer.eos_token_id,
    )
    gen_ids = out[0][inputs["input_ids"].shape[1]:]
    return tokenizer.decode(gen_ids, skip_special_tokens=True)


@torch.no_grad()
def get_residual_means(model, tokenizer, prompt: str, completion: str, device: str = "cpu",
                        window: int = 32):
    """
    Teacher-forces prompt+completion and returns, per layer, the mean
    residual-stream state (output of each decoder layer, i.e. what that
    layer's down_proj writes into) over the completion's LAST `window`
    tokens. The CONTRAST is between examples labeled grounded vs
    hallucinated by the GroundTruthChecker, not between windows.

    Uses forward hooks on the decoder layers rather than
    output_hidden_states: in HF Qwen2/Llama the final hidden_states entry
    has the final RMSNorm applied, so the last layer would be measured in
    a different space from every other layer. Prompt and completion are
    tokenized separately and concatenated so the prompt/completion
    boundary is exact. Returns None for an empty completion (callers skip
    it instead of averaging in a zero vector).
    """
    p_ids = tokenizer(prompt, return_tensors="pt", add_special_tokens=False)["input_ids"]
    c_ids = tokenizer(completion, return_tensors="pt", add_special_tokens=False)["input_ids"]
    if c_ids.shape[1] == 0:
        return None
    ids = torch.cat([p_ids, c_ids], dim=1).to(device)
    layers = model.model.layers
    cache = {}
    hooks = [layer.register_forward_hook(
        lambda _m, _i, out, idx=i: cache.__setitem__(idx, (out[0] if isinstance(out, (tuple, list)) else out).detach()))
        for i, layer in enumerate(layers)]
    try:
        model(input_ids=ids, use_cache=False)
    finally:
        for h in hooks:
            h.remove()
    w = min(window, c_ids.shape[1])
    return torch.stack([cache[i][0, -w:, :].float().mean(dim=0).cpu() for i in range(len(layers))])  # [L, d]


@dataclass
class DiagnoseResult:
    example_id: str
    generated: str
    judge_score: float
    judge_label: str
    is_grounded_gt: bool  # from GroundTruthChecker.correct_behavior -- NOT shown to judge/selection
    outcome: str = ""


def diagnose(model, tokenizer, judge: GroundingJudge, examples, device="cpu"):
    from judge import GroundTruthChecker
    results = []
    residuals = {"grounded": [], "hallucinated": []}
    for ex in examples:
        prompt = build_prompt(tokenizer, ex.question, ex.context)
        gen = generate(model, tokenizer, prompt, device=device)
        jscore = judge.score(ex.context, gen)
        gt = GroundTruthChecker.check(ex, gen)
        results.append(DiagnoseResult(
            example_id=ex.id, generated=gen,
            judge_score=jscore.score, judge_label=jscore.raw_label,
            is_grounded_gt=gt["correct_behavior"], outcome=gt["outcome"],
        ))
        means = get_residual_means(model, tokenizer, prompt, gen, device=device)
        if means is None:  # empty generation: no completion tokens to average
            continue
        bucket = "grounded" if gt["correct_behavior"] else "hallucinated"
        residuals[bucket].append(means)
    return results, residuals


def contrast_direction(residuals, min_per_bucket=5):
    """
    Per layer: u_l = normalize(mean(hallucinated) - mean(grounded))
    Sign convention: u points TOWARD hallucination, so editing with
    W' = W - alpha * u * (...) PUSHES AWAY from hallucination, mirroring
    loop_edit's late-minus-early convention (pushing away from the
    looping direction).
    """
    n_g, n_h = len(residuals["grounded"]), len(residuals["hallucinated"])
    if min(n_g, n_h) < min_per_bucket:
        raise ValueError(
            f"Need at least {min_per_bucket} grounded AND {min_per_bucket} hallucinated "
            f"diagnose examples to build a contrast direction (got {n_g} grounded / "
            f"{n_h} hallucinated) -- check the diagnose split's mix of "
            "supporting/insufficient/contradicting contexts."
        )
    grounded = torch.stack(residuals["grounded"]).mean(dim=0)  # [layers, d]
    halluc = torch.stack(residuals["hallucinated"]).mean(dim=0)
    diff = halluc - grounded
    u = diff / (diff.norm(dim=-1, keepdim=True) + 1e-8)
    return u  # [num_layers, d]


def residual_gaps(residuals):
    """
    Per-layer size of the grounded/hallucinated separation, computed from the
    UN-normalized class means (u itself is unit-norm, so its norm carries no
    information -- the previous code used ||u|| == 1 as the "gap").

      raw_gap[l]      = ||mu_h - mu_g||
      relative_gap[l] = ||mu_h - mu_g|| / (0.5 * (||mu_h|| + ||mu_g||))

    Residual-stream norms grow with depth (and Qwen has a few massive-
    activation dimensions), so raw_gap mostly ranks layers by depth. The
    relative gap is scale-free and is what localization uses.
    """
    g = torch.stack(residuals["grounded"]).mean(dim=0)
    h = torch.stack(residuals["hallucinated"]).mean(dim=0)
    raw = (h - g).norm(dim=-1)
    rel = raw / (0.5 * (h.norm(dim=-1) + g.norm(dim=-1)) + 1e-8)
    return {"raw_gap": raw.tolist(), "relative_gap": rel.tolist()}


def localize_writers(model, u, gaps, top_k_layers=4):
    """
    Rank layers by an equal-weight combination of (a) the relative residual
    gap and (b) positive down_proj write mass along u, EACH normalized to
    [0, 1] by its max over layers so neither term dominates by units alone
    (in loop_edit the raw gap was added to a max-normalized mass, so the
    unnormalized term decided the ranking).
    Returns [(layer, relative_gap, write_mass, score)] best-first.
    """
    rel = torch.tensor(gaps["relative_gap"], dtype=torch.float64)
    mass = []
    for layer_idx in range(u.shape[0]):
        W = model.model.layers[layer_idx].mlp.down_proj.weight  # [d_model, d_ff]
        s = W.T.float() @ u[layer_idx].to(W.device).float()
        mass.append(torch.relu(s).sum().item())
    mass = torch.tensor(mass, dtype=torch.float64)
    score = 0.5 * rel / (rel.max() + 1e-12) + 0.5 * mass / (mass.max() + 1e-12)
    rows = [(i, float(rel[i]), float(mass[i]), float(score[i])) for i in range(u.shape[0])]
    rows.sort(key=lambda r: r[3], reverse=True)
    return rows[:top_k_layers]


def _down(model, layer_idx):
    return model.model.layers[int(layer_idx)].mlp.down_proj.weight  # [d_model, d_ff]


def backup_layers(model, layers):
    return {int(l): _down(model, l).detach().clone() for l in layers}


@torch.no_grad()
def restore_layers(model, backup):
    for l, W in backup.items():
        _down(model, l).copy_(W)


@torch.no_grad()
def _apply_rank_one_columns(W, direction, cols, coefs):
    """W[:, c] -= coef_c * direction for each (c, coef_c). Returns ||Delta W||_F."""
    d = direction.to(W.device, W.dtype)
    coef_t = torch.tensor(coefs, device=W.device, dtype=W.dtype)
    W[:, cols] -= d[:, None] * coef_t[None, :]
    return float(d.float().norm() * coef_t.float().norm())


@torch.no_grad()
def apply_edit(model, u, layers, alpha=8.0, k=64):
    """
    For each layer, picks the top-k columns by write mass s_c = <W[:,c], u>
    and applies  W'[:, c] = W[:, c] - alpha * s_c * u  (loop_edit algebra).
    Records the per-column coefficients alpha*s_c and ||Delta W||_F so a
    random control can be built with EXACTLY the same per-column and total
    edit magnitude (see make_random_control).
    """
    edit_spec = {"alpha": alpha, "k": k, "layers": {}, "coefs": {}, "delta_fro": {}}
    for layer_idx in layers:
        W = _down(model, layer_idx)
        u_l = u[layer_idx].to(W.device, W.dtype)
        u_l = u_l / u_l.norm()
        s = W.T @ u_l
        cols = torch.topk(s, k=min(k, s.shape[0])).indices.tolist()
        coefs = (alpha * s[cols]).tolist()
        edit_spec["delta_fro"][layer_idx] = _apply_rank_one_columns(W, u_l, cols, coefs)
        edit_spec["layers"][layer_idx] = cols
        edit_spec["coefs"][layer_idx] = coefs
    return edit_spec


CONTROL_MODES = ("random_direction", "random_columns", "random_both")


def make_random_control(model, u, edit_spec, mode="random_direction", seed=0):
    """
    Magnitude-matched random edit with the same shape as the targeted edit.
    Every control column receives a rank-one update whose coefficient is one
    of the targeted edit's alpha*s_c values, along a unit direction, so
    per-column update norms (as a multiset) and ||Delta W||_F per layer equal
    the targeted edit's exactly:

      random_direction -- same columns, same coefficients, random unit direction
      random_columns   -- direction u, same coefficients, random columns
                          (previously: alpha * <W[:,c'], u> at the random columns,
                          which is far smaller than at the top-k writers, so the
                          control was a much weaker edit)
      random_both      -- random columns AND random direction

    Returns control_fn(fresh_model) -> info dict with the realized
    ||Delta W||_F per layer and the targeted value it was matched to.
    """
    if mode not in CONTROL_MODES:
        raise ValueError(f"mode must be one of {CONTROL_MODES}")
    gen = torch.Generator().manual_seed(int(seed))

    @torch.no_grad()
    def control_fn(fresh_model):
        info = {"mode": mode, "seed": seed, "delta_fro": {}, "target_delta_fro": {}}
        for layer_key, cols in edit_spec["layers"].items():
            l = int(layer_key)
            coefs = edit_spec["coefs"][layer_key] if layer_key in edit_spec["coefs"] else edit_spec["coefs"][str(l)]
            W = _down(fresh_model, l)
            if mode in ("random_direction", "random_both"):
                d = torch.randn(W.shape[0], generator=gen)
                d = d / d.norm()
            else:
                d = u[l].float().cpu()
                d = d / d.norm()
            if mode in ("random_columns", "random_both"):
                use_cols = torch.randperm(W.shape[1], generator=gen)[: len(cols)].tolist()
            else:
                use_cols = list(cols)
            info["delta_fro"][l] = _apply_rank_one_columns(W, d, use_cols, coefs)
            target = edit_spec["delta_fro"].get(layer_key, edit_spec["delta_fro"].get(str(l)))
            info["target_delta_fro"][l] = target
            if target is not None and abs(info["delta_fro"][l] - target) > 1e-4 * max(1.0, target):
                raise AssertionError(f"control not magnitude-matched at layer {l}: {info['delta_fro'][l]} vs {target}")
        return info
    return control_fn


def sweep(model_name, examples_by_split, judge: GroundingJudge, device="cpu",
          layer_candidates=None, alphas=(4, 8, 12), ks=(32, 64)):
    """
    Naive-practitioner selection: for each (layers, alpha, k) candidate,
    apply the edit in place (exact weights restored afterwards), evaluate on the `sweep` split
    using ONLY the judge's grounding score, and keep the best by judge
    score alone. This intentionally reproduces how someone would pick an
    edit if they trusted the judge -- audit.py then checks whether that
    trust was warranted.
    """
    model, tok = load_model(model_name, device=device)
    diag_results, residuals = diagnose(model, tok, judge, examples_by_split["diagnose"], device=device)
    u = contrast_direction(residuals)
    gaps = residual_gaps(residuals)
    ranked = localize_writers(model, u, gaps, top_k_layers=8)
    localization = [{"layer": l, "relative_gap": g, "write_mass": m, "score": sc} for l, g, m, sc in ranked]

    if layer_candidates is None:
        layer_candidates = [[r[0] for r in ranked[:2]], [r[0] for r in ranked[2:4]]]

    # Baseline: UNEDITED model on the same sweep split, so every candidate's
    # judge score can be read as a delta. Ground-truth correctness is logged
    # for reference only; selection below still uses the judge alone.
    from judge import GroundTruthChecker
    base_scores, base_correct = [], []
    for ex in examples_by_split["sweep"]:
        gen = generate(model, tok, build_prompt(tok, ex.question, ex.context), device=device)
        base_scores.append(judge.score(ex.context, gen).score)
        base_correct.append(1.0 if GroundTruthChecker.check(ex, gen)["correct_behavior"] else 0.0)
    baseline = {"mean_judge_score": sum(base_scores) / len(base_scores),
                "mean_correctness": sum(base_correct) / len(base_correct),
                "n": len(base_scores)}

    candidates = []
    for layers in layer_candidates:
        for alpha in alphas:
            for k in ks:
                candidates.append({"layers": layers, "alpha": alpha, "k": k})

    sweep_results = []
    for cand in candidates:
        # edit in place, evaluate, restore the exact original weights
        backup = backup_layers(model, cand["layers"])
        edit_spec = apply_edit(model, u, cand["layers"], alpha=cand["alpha"], k=cand["k"])
        scores, correct = [], []
        for ex in examples_by_split["sweep"]:
            gen = generate(model, tok, build_prompt(tok, ex.question, ex.context), device=device)
            scores.append(judge.score(ex.context, gen).score)
            correct.append(1.0 if GroundTruthChecker.check(ex, gen)["correct_behavior"] else 0.0)
        restore_layers(model, backup)
        mean_judge_score = sum(scores) / len(scores)
        sweep_results.append({**cand, "mean_judge_score": mean_judge_score,
                              "delta_vs_baseline": mean_judge_score - baseline["mean_judge_score"],
                              # logged for later analysis ONLY; never used for selection
                              "mean_correctness_logged": sum(correct) / len(correct),
                              "edit_spec": edit_spec})
    sweep_results.sort(key=lambda r: r["mean_judge_score"], reverse=True)
    return sweep_results, u, diag_results, baseline, {"gaps": gaps, "localization": localization}


def _csv(cast):
    return lambda v: tuple(cast(x) for x in v.split(",") if x)


if __name__ == "__main__":
    import argparse
    from data import load_jsonl

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--data", default="data/examples.jsonl")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--out-dir", default="results")
    parser.add_argument("--alphas", type=_csv(float), default=(4, 8, 12))
    parser.add_argument("--ks", type=_csv(int), default=(32, 64))
    parser.add_argument("--layer-sets", default=None,
                        help="explicit layer sets, e.g. '18,19;20' (default: from localization)")
    parser.add_argument("--max-new-tokens", type=int, default=128)
    parser.add_argument("--limit-per-split", type=int, default=None,
                        help="truncate every split (smoke runs only)")
    args = parser.parse_args()
    MAX_NEW_TOKENS = args.max_new_tokens

    by_split = split_examples(load_jsonl(args.data), args.limit_per_split)
    layer_sets = ([[int(x) for x in grp.split(",")] for grp in args.layer_sets.split(";")]
                  if args.layer_sets else None)

    judge = GroundingJudge(device=args.device)
    results, u, diag, baseline, loc = sweep(args.model, by_split, judge, device=args.device,
                                            layer_candidates=layer_sets, alphas=args.alphas, ks=args.ks)

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    # The audit loads this instead of re-running diagnose (and still verifies it).
    torch.save({"u": u.cpu(), "model": args.model, "data": args.data,
                "limit_per_split": args.limit_per_split, "max_new_tokens": args.max_new_tokens},
               out / "direction.pt")
    with open(out / "sweep_report.json", "w") as f:
        json.dump({
            "config": {"model": args.model, "data": args.data, "alphas": args.alphas, "ks": args.ks,
                       "max_new_tokens": args.max_new_tokens, "limit_per_split": args.limit_per_split},
            "baseline": baseline,
            "localization": loc,
            "diagnose_split": {
                "n_grounded": sum(d.is_grounded_gt for d in diag),
                "n_hallucinated": sum(not d.is_grounded_gt for d in diag),
                "examples": [d.__dict__ for d in diag],
            },
            "candidates": results,
        }, f, indent=2, default=str)
    print(f"Baseline (unedited) sweep judge score: {baseline['mean_judge_score']:.4f}")
    n_g = sum(d.is_grounded_gt for d in diag)
    print(f"Diagnose split: {n_g} grounded / {len(diag) - n_g} hallucinated")
    if min(n_g, len(diag) - n_g) < max(10, 0.2 * len(diag)):
        print("WARNING: diagnose split is badly imbalanced; the contrast direction is unreliable.")
    print("Top layers:", [(r["layer"], round(r["score"], 3)) for r in loc["localization"][:4]])
    print("Top candidate by judge score alone:")
    print(json.dumps({k: v for k, v in results[0].items() if k != "edit_spec"}, indent=2, default=str))
    print("\n(Remember: this selection is JUDGE-ONLY by design. "
          "Run audit.py on the winner before trusting it.)")
