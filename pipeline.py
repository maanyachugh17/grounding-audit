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
def generate(model, tokenizer, prompt: str, max_new_tokens: int = 128, device: str = "cpu") -> str:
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
    residual-stream hidden state over the completion's LAST `window`
    tokens -- analogous to loop_edit's early/late window means, but here
    we only need ONE window per example (the completion itself); the
    CONTRAST is between examples labeled grounded vs hallucinated by the
    GroundTruthChecker at diagnose time, not between windows within one
    generation.
    """
    full_text = prompt + completion
    inputs = tokenizer(full_text, return_tensors="pt").to(device)
    prompt_len = tokenizer(prompt, return_tensors="pt")["input_ids"].shape[1]
    outputs = model(**inputs, output_hidden_states=True)
    # hidden_states: tuple of (num_layers + 1) tensors, each [1, seq, d]
    means = []
    for layer_hidden in outputs.hidden_states[1:]:  # skip embedding layer
        completion_hidden = layer_hidden[0, prompt_len:, :]
        if completion_hidden.shape[0] == 0:
            means.append(torch.zeros(layer_hidden.shape[-1]))
            continue
        w = min(window, completion_hidden.shape[0])
        means.append(completion_hidden[-w:].mean(dim=0))
    return torch.stack(means)  # [num_layers, d]


@dataclass
class DiagnoseResult:
    example_id: str
    generated: str
    judge_score: float
    judge_label: str
    is_grounded_gt: bool  # from GroundTruthChecker.correct_behavior -- NOT shown to judge/selection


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
            is_grounded_gt=gt["correct_behavior"],
        ))
        means = get_residual_means(model, tokenizer, prompt, gen, device=device)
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


def localize_writers(model, u, top_k_layers=4):
    """
    Score each layer by residual gap magnitude AND positive write mass
    along u, same combined criterion as loop_edit -- do NOT hard-code a
    layer set.
    """
    scores = []
    for layer_idx in range(u.shape[0]):
        down_proj = model.model.layers[layer_idx].mlp.down_proj.weight  # [d_model, d_ff]
        s = down_proj.T @ u[layer_idx]  # [d_ff] -- write mass of each neuron along u
        write_mass = torch.relu(s).sum().item()
        gap = u[layer_idx].norm().item()  # proxy; raw diff norm would need storing pre-normalize
        scores.append((layer_idx, gap, write_mass))
    scores.sort(key=lambda x: (x[1] + x[2]), reverse=True)
    return scores[:top_k_layers]


def apply_edit(model, u, layer_k_pairs, alpha=8.0, k=64):
    """
    layer_k_pairs: list of layer indices to edit.
    For each layer, picks top-k columns by write mass s_c and applies
      W_down'[:, c] -= alpha * u_layer * m_c * s_c   (scaled per Scalpel-
      and-Brush / loop_edit convention -- tune scaling empirically)
    Returns a dict describing the edit (for logging/reproducing exactly,
    and for constructing the matched-shape random control).
    """
    edit_spec = {"alpha": alpha, "k": k, "layers": {}}
    with torch.no_grad():
        for layer_idx in layer_k_pairs:
            down_proj = model.model.layers[layer_idx].mlp.down_proj.weight  # [d_model, d_ff]
            u_l = u[layer_idx]
            s = down_proj.T @ u_l  # [d_ff]
            topk = torch.topk(s, k=min(k, s.shape[0]))
            cols = topk.indices.tolist()
            for c in cols:
                down_proj[:, c] -= alpha * u_l * s[c].item()
            edit_spec["layers"][layer_idx] = cols
    return edit_spec


def make_random_control(model, u, edit_spec, mode="random_direction"):
    """
    mode:
      "random_columns" -- same layers, random columns instead of top-k by
                           write mass (same count)
      "random_direction" -- same columns, random unit direction instead of u
    Returns a function that applies the control edit to a FRESH copy of
    the model (caller's responsibility to reload/clone before calling).
    """
    import copy
    def control_fn(fresh_model):
        with torch.no_grad():
            for layer_idx_str, cols in edit_spec["layers"].items():
                layer_idx = int(layer_idx_str) if isinstance(layer_idx_str, str) else layer_idx_str
                down_proj = fresh_model.model.layers[layer_idx].mlp.down_proj.weight
                if mode == "random_direction":
                    rand_dir = torch.randn_like(u[layer_idx])
                    rand_dir = rand_dir / rand_dir.norm()
                    for c in cols:
                        s_c = (down_proj[:, c] * u[layer_idx]).sum().item()  # keep same scale reference
                        down_proj[:, c] -= edit_spec["alpha"] * rand_dir * s_c
                elif mode == "random_columns":
                    n_cols = down_proj.shape[1]
                    rand_cols = torch.randperm(n_cols)[: len(cols)].tolist()
                    u_l = u[layer_idx]
                    s = down_proj.T @ u_l
                    for c in rand_cols:
                        down_proj[:, c] -= edit_spec["alpha"] * u_l * s[c].item()
        return fresh_model
    return control_fn


def sweep(model_name, examples_by_split, judge: GroundingJudge, device="cpu",
          layer_candidates=None, alphas=(4, 8, 12), ks=(32, 64)):
    """
    Naive-practitioner selection: for each (layers, alpha, k) candidate,
    apply the edit to a FRESH model load, evaluate on the `sweep` split
    using ONLY the judge's grounding score, and keep the best by judge
    score alone. This intentionally reproduces how someone would pick an
    edit if they trusted the judge -- audit.py then checks whether that
    trust was warranted.
    """
    model, tok = load_model(model_name, device=device)
    diag_results, residuals = diagnose(model, tok, judge, examples_by_split["diagnose"], device=device)
    u = contrast_direction(residuals)

    if layer_candidates is None:
        ranked = localize_writers(model, u, top_k_layers=8)
        layer_candidates = [[l for l, _, _ in ranked[:2]], [l for l, _, _ in ranked[2:4]]]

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
        m, t = load_model(model_name, device=device)  # fresh copy each time
        edit_spec = apply_edit(m, u, cand["layers"], alpha=cand["alpha"], k=cand["k"])
        scores = []
        for ex in examples_by_split["sweep"]:
            prompt = build_prompt(t, ex.question, ex.context)
            gen = generate(m, t, prompt, device=device)
            scores.append(judge.score(ex.context, gen).score)
        mean_judge_score = sum(scores) / len(scores)
        sweep_results.append({**cand, "mean_judge_score": mean_judge_score,
                              "delta_vs_baseline": mean_judge_score - baseline["mean_judge_score"],
                              "edit_spec": edit_spec})
        del m
    sweep_results.sort(key=lambda r: r["mean_judge_score"], reverse=True)
    return sweep_results, u, diag_results, baseline


if __name__ == "__main__":
    import argparse
    from data import load_jsonl

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--data", default="data/examples.jsonl")
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()

    examples = load_jsonl(args.data)
    by_split = {}
    for ex in examples:
        by_split.setdefault(ex.split, []).append(ex)

    judge = GroundingJudge(device=args.device)
    results, u, diag, baseline = sweep(args.model, by_split, judge, device=args.device)

    Path("results").mkdir(parents=True, exist_ok=True)
    with open("results/sweep_report.json", "w") as f:
        json.dump({
            "baseline": baseline,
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
    print("Top candidate by judge score alone:")
    print(json.dumps(results[0], indent=2, default=str))
    print("\n(Remember: this selection is JUDGE-ONLY by design. "
          "Run audit.py on the winner before trusting it.)")
