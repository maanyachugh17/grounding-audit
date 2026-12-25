import numpy as np, pytest
from gstats import *


def test_cluster_bootstrap_covers_known_effect():
    rng = np.random.default_rng(0)
    clusters = np.repeat(np.arange(60), 3)
    base = rng.normal(0, 1, 180); eff = 0.5
    r = paired_cluster_bootstrap(base, base + eff + rng.normal(0, 0.2, 180), clusters, n_boot=2000)
    assert r["ci"][0] < 0.5 < r["ci"][1] and r["n_clusters"] == 60


def test_clustering_widens_interval_when_within_fact_correlated():
    rng = np.random.default_rng(1)
    fact_shift = np.repeat(rng.normal(0, 1, 40), 3)  # all 3 examples of a fact move together
    a = np.zeros(120); b = fact_shift + rng.normal(0, 0.05, 120)
    cl = np.repeat(np.arange(40), 3)
    wide = paired_cluster_bootstrap(a, b, cl, n_boot=3000)["ci"]
    naive = paired_cluster_bootstrap(a, b, np.arange(120), n_boot=3000)["ci"]
    assert (wide[1] - wide[0]) > 1.4 * (naive[1] - naive[0])


def test_sign_flip_null_and_effect():
    rng = np.random.default_rng(2); cl = np.arange(50)
    a = rng.normal(0, 1, 50)
    assert cluster_sign_flip_p(a, a + rng.normal(0, 1, 50), cl, n_perm=5000) > 0.05
    assert cluster_sign_flip_p(a, a + 1.0 + rng.normal(0, .2, 50), cl, n_perm=5000) < 0.001


def test_holm_matches_hand_calc():
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def test_tost_requires_ci_inside_margin_not_mere_nonsignificance():
    rng = np.random.default_rng(3); cl = np.arange(20)
    a = rng.normal(0, 1, 20); b = a + rng.normal(0, 1, 20)  # noisy: not significant, NOT equivalent
    assert not tost_equivalence(a, b, cl, margin=0.1)["equivalent"]
    cl2 = np.arange(400); a2 = rng.normal(0, 1, 400); b2 = a2 + rng.normal(0, .05, 400)
    assert tost_equivalence(a2, b2, cl2, margin=0.2)["equivalent"]


def test_rank_vs_controls_smallest_p_is_one_over_n_plus_one():
    r = rank_vs_controls(10.0, list(np.linspace(0, 1, 30)))
    assert r["p_rank"] == pytest.approx(1 / 31)
    assert rank_vs_controls(0.5, list(np.linspace(0, 1, 30)))["p_rank"] > 0.4


def test_power_helpers_monotone():
    assert power_paired_continuous(1.0, 0.1) > power_paired_continuous(1.0, 0.2)
    assert power_paired_binary(0.3, 0.05) > power_paired_binary(0.3, 0.1)


def test_winners_curse_detects_optimism():
    rng = np.random.default_rng(4)
    true = np.zeros(40); sel = true + rng.normal(0, 1, 40); val = true + rng.normal(0, 1, 40)
    assert winners_curse_estimate(sel, val)["optimism"] > 0.5
