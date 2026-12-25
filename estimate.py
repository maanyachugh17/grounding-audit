"""Compute estimator: hours = (#variants x examples) x seconds/example. Measure s/ex with the bench command in
RESEARCH_PROGRESS.md and pass it in; defaults are the CPU measurement from this container (4 cores, Qwen2.5-0.5B, 128 new tokens)."""
import argparse
ap = argparse.ArgumentParser()
ap.add_argument("--sec-per-example", type=float, default=0.48)
ap.add_argument("--layers", type=int, default=24)
ap.add_argument("--alphas", type=int, default=4); ap.add_argument("--signs", type=int, default=2)
ap.add_argument("--ks", type=int, default=2)
ap.add_argument("--seeds", type=int, default=30); ap.add_argument("--families", type=int, default=4)
ap.add_argument("--n-sweep", type=int, default=96); ap.add_argument("--n-test", type=int, default=141)
ap.add_argument("--n-holdout", type=int, default=150)
ap.add_argument("--search-budget", type=int, default=48); ap.add_argument("--search-repeats", type=int, default=30)
a = ap.parse_args()
h = lambda n: n * a.sec_per_example / 3600
single = a.layers * a.alphas * a.signs * a.ks
rows = [("per-layer sweep (single layers)", single, a.n_sweep),
        ("main audit: base + winner + zero-strength", 3, a.n_test + a.n_holdout),
        (f"controls: {a.families} families x {a.seeds} seeds, test+holdout", a.families * a.seeds, a.n_test + a.n_holdout),
        (f"matched random search: {a.search_repeats} repeats x {a.search_budget} candidates (sweep split)",
         a.search_repeats * a.search_budget, a.n_sweep)]
tot = 0
for name, nv, ne in rows:
    t = h(nv * ne); tot += t; print(f"{t:8.1f} h  {name}  [{nv} variants x {ne} ex]")
print(f"{tot:8.1f} h  TOTAL per model/dataset at {a.sec_per_example}s/example")
