"""Edit algebra, magnitude-matched controls, gap normalization, activation capture.

Uses a tiny random-weight Qwen2 so it runs on CPU in seconds with no downloads.
"""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

torch = pytest.importorskip("torch")
transformers = pytest.importorskip("transformers")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as P  # noqa: E402


@pytest.fixture(scope="module")
def tiny():
    torch.manual_seed(0)
    cfg = transformers.Qwen2Config(vocab_size=64, hidden_size=32, intermediate_size=96, num_hidden_layers=4,
                                   num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=64)
    m = transformers.Qwen2ForCausalLM(cfg).eval()
    L, d = cfg.num_hidden_layers, cfg.hidden_size
    u = torch.randn(L, d)
    u = u / u.norm(dim=-1, keepdim=True)
    return m, u


def W(m, l):
    return m.model.layers[l].mlp.down_proj.weight


def test_edit_matches_formula_and_restores(tiny):
    m, u = tiny
    W0 = W(m, 1).detach().clone()
    bk = P.backup_layers(m, [1])
    spec = P.apply_edit(m, u, [1], alpha=4.0, k=8)
    s = W0.T @ u[1]
    cols = torch.topk(s, 8).indices
    expected = W0.clone()
    expected[:, cols] -= 4.0 * u[1][:, None] * s[cols][None, :]
    assert torch.allclose(W(m, 1), expected, atol=1e-5)
    assert spec["delta_fro"][1] == pytest.approx(float((W(m, 1) - W0).norm()), rel=1e-4)
    P.restore_layers(m, bk)
    assert torch.equal(W(m, 1), W0)


@pytest.mark.parametrize("mode", P.CONTROL_MODES)
def test_controls_are_magnitude_matched(tiny, mode):
    m, u = tiny
    layers = [1, 2]
    bk = P.backup_layers(m, layers)
    W0 = {l: W(m, l).detach().clone() for l in layers}
    spec = P.apply_edit(m, u, layers, alpha=8.0, k=8)
    target_cols = {l: (W(m, l) - W0[l]).norm(dim=0) for l in layers}
    P.restore_layers(m, bk)

    info = P.make_random_control(m, u, spec, mode=mode, seed=3)(m)
    for l in layers:
        D = W(m, l) - W0[l]
        # total Frobenius norm matches the targeted edit
        assert float(D.norm()) == pytest.approx(spec["delta_fro"][l], rel=1e-4)
        assert info["delta_fro"][l] == pytest.approx(spec["delta_fro"][l], rel=1e-4)
        # per-column update norms match as a multiset
        got = torch.sort(D.norm(dim=0)[D.norm(dim=0) > 0]).values
        want = torch.sort(target_cols[l][target_cols[l] > 0]).values
        assert torch.allclose(got, want, rtol=1e-4)
        touched = set(torch.nonzero(D.norm(dim=0) > 0).flatten().tolist())
        if mode == "random_direction":
            assert touched == set(spec["layers"][l])
        # direction: rank one; u for random_columns, not u otherwise
        Ucol = D[:, D.norm(dim=0).argmax()]
        cos = abs(float(torch.nn.functional.cosine_similarity(Ucol, u[l], dim=0)))
        assert (cos > 0.999) == (mode == "random_columns")
    P.restore_layers(m, bk)


def test_controls_seeded(tiny):
    m, u = tiny
    bk = P.backup_layers(m, [1])
    spec = P.apply_edit(m, u, [1], alpha=8.0, k=8)
    P.restore_layers(m, bk)
    outs = []
    for _ in range(2):
        P.make_random_control(m, u, spec, mode="random_both", seed=7)(m)
        outs.append(W(m, 1).detach().clone())
        P.restore_layers(m, bk)
    assert torch.equal(outs[0], outs[1])


def test_old_random_columns_was_not_matched(tiny):
    """Documents the bug: alpha*<W[:,c],u> at random columns is far smaller than at the top-k writers."""
    m, u = tiny
    s = W(m, 1).T @ u[1]
    top = torch.topk(s, 8).values.abs().norm()
    rand = s[torch.randperm(s.shape[0], generator=torch.Generator().manual_seed(0))[:8]].abs().norm()
    assert rand < top


def test_gap_is_not_unit_norm_and_is_scale_free():
    torch.manual_seed(0)
    L, d = 3, 16
    g = [torch.randn(L, d) for _ in range(6)]
    h = [x + torch.tensor([0.1, 1.0, 0.1])[:, None] * torch.ones(L, d) for x in torch.randn(6, L, d)]
    gaps = P.residual_gaps({"grounded": g, "hallucinated": h})
    assert len(set(round(x, 6) for x in gaps["raw_gap"])) == L  # varies by layer (old code: always 1.0)
    big = P.residual_gaps({"grounded": [x * 100 for x in g], "hallucinated": [x * 100 for x in h]})
    assert big["relative_gap"] == pytest.approx(gaps["relative_gap"], rel=1e-4)
    assert big["raw_gap"][1] == pytest.approx(100 * gaps["raw_gap"][1], rel=1e-4)


def test_localization_uses_both_terms(tiny):
    m, u = tiny
    rows = P.localize_writers(m, u, {"relative_gap": [1.0, 0.0, 0.0, 0.0]}, top_k_layers=4)
    scores = {r[0]: r[3] for r in rows}
    assert all(0.0 <= sc <= 1.0 for sc in scores.values())
    assert scores[0] >= 0.5  # max-normalized gap contributes 0.5
    # write-mass term alone still ranks the other layers
    assert len({round(scores[l], 6) for l in (1, 2, 3)}) > 1


class _Tok:
    """Maps characters to ids; enough for get_residual_means."""
    def __call__(self, text, return_tensors=None, add_special_tokens=False):
        return {"input_ids": torch.tensor([[ord(c) % 64 for c in text]], dtype=torch.long)}


def test_residual_means_are_pre_final_norm(tiny):
    m, _ = tiny
    tok = _Tok()
    means = P.get_residual_means(m, tok, "prompt:", "answer text", window=4)
    ids = tok("prompt:answer text")["input_ids"]
    hs = m(input_ids=ids, output_hidden_states=True).hidden_states
    L = len(m.model.layers)
    for l in range(L - 1):
        assert torch.allclose(means[l], hs[l + 1][0, -4:].mean(0), atol=1e-5)
    # HF's last hidden_states entry is post-final-norm; ours must be the raw layer output
    assert not torch.allclose(means[L - 1], hs[L][0, -4:].mean(0), atol=1e-3)
    assert P.get_residual_means(m, tok, "prompt:", "", window=4) is None


def test_split_examples_rejects_fact_leakage():
    mk = lambda split, f: SimpleNamespace(id=f, split=split, fact_id=f)
    ok = P.split_examples([mk("sweep", "a"), mk("sweep", "a"), mk("test", "b")])
    assert set(ok) == {"sweep", "test"}
    with pytest.raises(ValueError):
        P.split_examples([mk("sweep", "a"), mk("test", "a")])
    with pytest.raises(ValueError):  # unlabeled data cannot be checked
        P.split_examples([mk("sweep", "")])
