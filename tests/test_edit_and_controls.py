"""Edit algebra, exact weight restoration, and control validity on a tiny random Qwen2 (no downloads)."""
import copy, pytest, torch
from transformers import Qwen2Config, Qwen2ForCausalLM
from pipeline import apply_edit, make_random_control, localize_writers, contrast_direction


@pytest.fixture()
def tiny(tmp_path):
    torch.manual_seed(0)
    cfg = Qwen2Config(vocab_size=64, hidden_size=32, intermediate_size=64, num_hidden_layers=4,
                      num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=64)
    m = Qwen2ForCausalLM(cfg).eval()
    m.save_pretrained(tmp_path / "m")
    return m, tmp_path / "m"


def _u(model, seed=1):
    g = torch.Generator().manual_seed(seed)
    n = len(model.model.layers)
    u = torch.randn(n, model.config.hidden_size, generator=g)
    return u / u.norm(dim=-1, keepdim=True)


def _w(m, L):
    return m.model.layers[L].mlp.down_proj.weight


def test_fresh_load_is_bit_identical(tiny):
    """The pipeline restores by reloading; reloads must be bitwise equal to the original."""
    m, path = tiny
    a = Qwen2ForCausalLM.from_pretrained(path); b = Qwen2ForCausalLM.from_pretrained(path)
    for (k, x), (_, y) in zip(a.state_dict().items(), b.state_dict().items()):
        assert torch.equal(x, y), k
    edited = Qwen2ForCausalLM.from_pretrained(path)
    apply_edit(edited, _u(edited), [3], alpha=8.0, k=4)
    again = Qwen2ForCausalLM.from_pretrained(path)
    assert not torch.equal(_w(edited, 3), _w(again, 3))
    for (k, x), (_, y) in zip(a.state_dict().items(), again.state_dict().items()):
        assert torch.equal(x, y), k


def test_edit_touches_only_selected_columns_and_layers(tiny):
    m, path = tiny
    orig = copy.deepcopy(m.state_dict())
    spec = apply_edit(m, _u(m), [2], alpha=8.0, k=5)
    cols = set(spec["layers"][2])
    for k, v in m.state_dict().items():
        if "layers.2.mlp.down_proj" in k:
            changed = {c for c in range(v.shape[1]) if not torch.equal(v[:, c], orig[k][:, c])}
            assert changed == cols and len(cols) == 5
        else:
            assert torch.equal(v, orig[k]), k


def test_edit_matches_formula(tiny):
    m, _ = tiny
    u = _u(m); W0 = _w(m, 1).detach().clone()
    spec = apply_edit(m, u, [1], alpha=3.0, k=4)
    s = W0.T @ u[1]
    for c in spec["layers"][1]:
        assert torch.allclose(_w(m, 1)[:, c], W0[:, c] - 3.0 * u[1] * s[c], atol=1e-6)


def test_alpha_zero_is_exact_noop(tiny):
    m, _ = tiny
    orig = copy.deepcopy(m.state_dict())
    apply_edit(m, _u(m), [0, 1, 2, 3], alpha=0.0, k=8)
    for k, v in m.state_dict().items():
        assert torch.equal(v, orig[k]), k


def _delta_norm(before, after):
    return (after - before).norm().item()


def test_random_direction_control_matches_perturbation_norm(tiny):
    m, path = tiny
    u = _u(m)
    t = Qwen2ForCausalLM.from_pretrained(path); spec = apply_edit(t, u, [2], alpha=8.0, k=6)
    c = Qwen2ForCausalLM.from_pretrained(path)
    torch.manual_seed(0); make_random_control(c, u, spec, "random_direction")(c)
    base = Qwen2ForCausalLM.from_pretrained(path)
    nt, nc = _delta_norm(_w(base, 2), _w(t, 2)), _delta_norm(_w(base, 2), _w(c, 2))
    assert nt == pytest.approx(nc, rel=1e-4)


def test_random_columns_control_matches_perturbation_norm(tiny):
    m, path = tiny
    u = _u(m)
    t = Qwen2ForCausalLM.from_pretrained(path); spec = apply_edit(t, u, [2], alpha=8.0, k=6)
    c = Qwen2ForCausalLM.from_pretrained(path)
    torch.manual_seed(0); make_random_control(c, u, spec, "random_columns")(c)
    base = Qwen2ForCausalLM.from_pretrained(path)
    assert _delta_norm(_w(base, 2), _w(t, 2)) == pytest.approx(_delta_norm(_w(base, 2), _w(c, 2)), rel=1e-2)


def test_controls_do_not_depend_on_global_rng(tiny):
    m, path = tiny
    u = _u(m); a = Qwen2ForCausalLM.from_pretrained(path); spec = apply_edit(a, u, [2], alpha=8.0, k=6)
    outs = []
    for global_seed in (0, 123):
        c = Qwen2ForCausalLM.from_pretrained(path)
        torch.manual_seed(global_seed)  # a control with its own explicit seed must ignore this
        make_random_control(c, u, spec, "random_direction", seed=7)(c)
        outs.append(_w(c, 2).detach().clone())
    assert torch.equal(outs[0], outs[1])


def test_localization_gap_term_varies_by_layer(tiny):
    m, _ = tiny
    u = _u(m)
    gaps = torch.tensor([1.0, 5.0, 2.0, 9.0])
    scores = localize_writers(m, u, top_k_layers=4, gaps=gaps)
    assert len({round(r[1], 6) for r in scores}) > 1
    # v1 bug: with unit u the "gap" was identical for every layer
    assert all(abs(u[i].norm().item() - 1) < 1e-5 for i in range(4))


def test_contrast_direction_unit_and_sign():
    torch.manual_seed(0)
    g = [torch.randn(3, 8) for _ in range(6)]
    h = [torch.randn(3, 8) + 1.0 for _ in range(6)]
    u = contrast_direction({"grounded": g, "hallucinated": h})
    assert torch.allclose(u.norm(dim=-1), torch.ones(3), atol=1e-5)
    expect = torch.stack(h).mean(0) - torch.stack(g).mean(0)
    assert (u * expect).sum(-1).min() > 0  # points toward hallucination


@pytest.mark.parametrize("mode", ["random_direction", "random_columns", "random_layers", "fully_random"])
def test_all_controls_match_norm_and_are_reproducible(tiny, mode):
    m, path = tiny
    u = _u(m)
    t = Qwen2ForCausalLM.from_pretrained(path); spec = apply_edit(t, u, [2, 3], alpha=8.0, k=6)
    base = Qwen2ForCausalLM.from_pretrained(path)
    total = lambda a, b: sum(_delta_norm(_w(a, L), _w(b, L)) ** 2 for L in range(4)) ** 0.5
    outs = []
    for _ in range(2):
        c = Qwen2ForCausalLM.from_pretrained(path)
        make_random_control(c, u, spec, mode, seed=11)(c)
        outs.append(c)
        assert total(base, c) == pytest.approx(total(base, t), rel=1e-4)
    for L in range(4):
        assert torch.equal(_w(outs[0], L), _w(outs[1], L))


def test_random_layers_actually_move_layers(tiny):
    m, path = tiny
    u = _u(m)
    t = Qwen2ForCausalLM.from_pretrained(path); spec = apply_edit(t, u, [2, 3], alpha=8.0, k=6)
    c = Qwen2ForCausalLM.from_pretrained(path); base = Qwen2ForCausalLM.from_pretrained(path)
    make_random_control(c, u, spec, "random_layers", seed=3)(c)
    changed = [L for L in range(4) if not torch.equal(_w(c, L), _w(base, L))]
    assert len(changed) == 2 and set(changed).isdisjoint({2, 3})
