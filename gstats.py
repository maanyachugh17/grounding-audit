"""Statistics for paired, fact-clustered comparisons. Unit of analysis = fact (cluster), not example:
the three context conditions of one fact are not independent."""
from __future__ import annotations
import numpy as np


def cluster_means(diff, clusters):
    """Per-cluster mean of per-example paired differences. Returns (ids, means)."""
    diff = np.asarray(diff, float)
    ids = sorted(set(clusters))
    idx = {c: i for i, c in enumerate(ids)}
    s = np.zeros(len(ids)); n = np.zeros(len(ids))
    for d, c in zip(diff, clusters):
        s[idx[c]] += d; n[idx[c]] += 1
    return ids, s / n


def paired_cluster_bootstrap(a, b, clusters, n_boot=10000, seed=0, level=0.95):
    """Effect = mean(b - a), averaged within fact then across facts. Percentile CI over fact resamples."""
    d = np.asarray(b, float) - np.asarray(a, float)
    _, m = cluster_means(d, clusters)
    rng = np.random.default_rng(seed)
    boots = m[rng.integers(0, len(m), size=(n_boot, len(m)))].mean(1)
    lo, hi = np.percentile(boots, [(1 - level) / 2 * 100, (1 + level) / 2 * 100])
    return {"effect": float(m.mean()), "ci": [float(lo), float(hi)], "n_clusters": int(len(m)),
            "n_examples": int(len(d)), "level": level,
            "cohens_dz": float(m.mean() / m.std(ddof=1)) if m.std(ddof=1) > 0 else float("nan")}


def cluster_sign_flip_p(a, b, clusters, n_perm=50000, seed=0):
    """Two-sided paired permutation (sign-flip) test over fact-level mean differences."""
    d = np.asarray(b, float) - np.asarray(a, float)
    _, m = cluster_means(d, clusters)
    rng = np.random.default_rng(seed)
    obs = abs(m.mean())
    perm = np.abs((rng.choice([-1.0, 1.0], size=(n_perm, len(m))) * m).mean(1))
    return float((np.sum(perm >= obs - 1e-12) + 1) / (n_perm + 1))


def holm(ps):
    ps = np.asarray(ps, float)
    order = np.argsort(ps); adj = np.empty(len(ps)); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (len(ps) - rank) * ps[i]); adj[i] = min(1.0, run)
    return adj.tolist()


def tost_equivalence(a, b, clusters, margin, n_boot=10000, seed=0):
    """Equivalence via the CI-inclusion form of TOST: equivalent at level 0.05 iff the 90% CI of the
    effect lies inside (-margin, +margin). Non-significance is NOT equivalence; the margin must be
    chosen (and justified) before looking at data."""
    r = paired_cluster_bootstrap(a, b, clusters, n_boot=n_boot, seed=seed, level=0.90)
    lo, hi = r["ci"]
    return {**r, "margin": margin, "equivalent": bool(lo > -margin and hi < margin)}


def rank_vs_controls(target_effect, control_effects, higher_is_better=True):
    """One-sided permutation-style p of the targeted effect against the control distribution:
    p = (1 + #{controls at least as good}) / (1 + N). With N=30 the smallest attainable p is 1/31."""
    c = np.asarray(control_effects, float)
    better = np.sum(c >= target_effect) if higher_is_better else np.sum(c <= target_effect)
    return {"n_controls": int(len(c)), "target": float(target_effect),
            "control_mean": float(c.mean()), "control_sd": float(c.std(ddof=1)) if len(c) > 1 else float("nan"),
            "control_max": float(c.max()), "control_min": float(c.min()),
            "p_rank": float((1 + better) / (1 + len(c))),
            "z": float((target_effect - c.mean()) / c.std(ddof=1)) if len(c) > 1 and c.std(ddof=1) > 0 else float("nan")}


def power_paired_continuous(sd_diff, effect, alpha=0.05, power=0.8):
    """Clusters needed for a paired t-type test to detect `effect` given SD of fact-level differences."""
    from scipy.stats import norm
    z = norm.ppf(1 - alpha / 2) + norm.ppf(power)
    return int(np.ceil((z * sd_diff / effect) ** 2))


def power_paired_binary(p_discordant, effect, alpha=0.05, power=0.8):
    """McNemar-style n for a paired difference `effect` in proportions with discordance rate p_discordant."""
    from scipy.stats import norm
    za, zb = norm.ppf(1 - alpha / 2), norm.ppf(power)
    return int(np.ceil(((za * np.sqrt(p_discordant) + zb * np.sqrt(p_discordant - effect ** 2)) / effect) ** 2))


def winners_curse_estimate(candidate_scores_sel, candidate_scores_val):
    """Selection bias: mean (selection-split score of winner) - (its independent-split score), plus the
    rank correlation between the two splits across candidates."""
    from scipy.stats import spearmanr
    s, v = np.asarray(candidate_scores_sel, float), np.asarray(candidate_scores_val, float)
    w = int(np.argmax(s))
    rho = spearmanr(s, v).statistic if len(s) > 2 else float("nan")
    return {"winner_sel": float(s[w]), "winner_val": float(v[w]), "optimism": float(s[w] - v[w]),
            "spearman_sel_val": float(rho)}
