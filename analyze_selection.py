"""Post-hoc analysis of arc_v2's complete 192-candidate sweep and matched controls.

Reuses original recorded judge and checker-v2 outputs, without model inference.
No p-value is reported for across-candidate correlations or matched-control ranks.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

EXPECTED_BLOBS = {
    "sweep_candidates.jsonl": "2e996e7d1ae1d55922814877c71b77ddaece7fa7",
    "gens/sweep/base.jsonl": "ae9b23d95a8f9ee49ea13bd8aa617c3861bda9ec",
    "audit_report.json": "8a0f2e3773e5f1b9b666251fb6151a6be029ee82",
    "exploratory_metric_analysis.json": "47cacfb5768a2685e53cec537971fdeba40348d6",
}
FAMILIES = ("random_direction", "random_columns", "random_layers", "fully_random")


def git_blob_sha(path):
    # Git blob SHA matches the verified source files on GitHub, independent of Git checkout.
    # Normalize Windows checkout CRLF to the original blob's LF if necessary.
    raw = path.read_bytes()
    def digest(b):
        return hashlib.sha1(f"blob {len(b)}\0".encode() + b).hexdigest()
    return digest(raw), digest(raw.replace(b"\r\n", b"\n"))


def jsonl(path):
    return [json.loads(s) for s in path.read_text(encoding="utf-8").splitlines() if s.strip()]


def read_inputs(run):
    for name, sha in EXPECTED_BLOBS.items():
        if sha not in git_blob_sha(run / name):
            raise ValueError(f"Source files differ from verified arc_v2 artifact: {name}")
    return (jsonl(run / "sweep_candidates.jsonl"), jsonl(run / "gens/sweep/base.jsonl"),
            json.loads((run / "audit_report.json").read_text()),
            json.loads((run / "exploratory_metric_analysis.json").read_text()))


def analyze(candidates, base, audit):
    import numpy as np
    from scipy.stats import spearmanr
    j = np.array([x["judge"] for x in candidates])
    c = np.array([x["correct"] for x in candidates])
    b_j = np.mean([x["judge_score"] for x in base])
    b_c = np.mean([x["correct_behavior"] for x in base])
    win = candidates[int(j.argmax())]
    oracle = [x for x in candidates if x["correct"] == c.max()]
    if len(candidates) != 192 or len(base) != 96 or len({x["id"] for x in candidates}) != 192:
        raise ValueError("Wrong candidate grid or selection set")
    if win["id"] != audit["frozen"]["winner"]["id"]:
        raise ValueError("Selection does not reconstruct")
    controls = {}
    for split in ("test", "holdout"):
        controls[split] = {}
        for metric in ("judge", "correctness"):
            r = audit["splits"][split][metric]
            controls[split][metric] = {
                "target_effect": r["effect"], "target_ci": r["ci"],
                "families": {fam: {k: r["vs_controls"][fam][k] for k in
                                  ("n_controls", "control_min", "control_max", "control_mean", "control_sd", "p_rank")}
                             for fam in FAMILIES},
                "target_below_all_family_minima": bool(all(r["effect"] < r["vs_controls"][f]["control_min"] for f in FAMILIES))}
    win_norm = audit["norms"]["winner"]
    norms = [x for f in FAMILIES for x in audit["norms"]["controls"][f]]
    return {
        "analysis_status": "exploratory, all inputs previously observed",
        "n_candidates": len(candidates), "n_selection_examples": len(base),
        "selection_base": {"judge": float(b_j), "checker_v2": float(b_c)},
        "judge_winner": {k: win[k] for k in ("id", "judge", "correct", "perturbation_norm")},
        "checker_v2_max_candidates": [{k: x[k] for k in ("id", "judge", "correct")} for x in oracle],
        "checker_v2_distinct_values": len(set(c)),
        "spearman_judge_vs_checker_v2": float(spearmanr(j, c).statistic),
        "judge_improve_over_base_count": int(sum(j > b_j)),
        "checker_improve_over_base_count": int(sum(c > b_c)),
        "both_improve_over_base_count": int(sum((j > b_j) & (c > b_c))),
        "judge_improve_without_checker_improve_count": int(sum((j > b_j) & (c <= b_c))),
        "matched_controls": controls,
        "perturbation_norms": {"target": win_norm, "n_controls": len(norms),
                              "min": min(norms), "max": max(norms),
                              "max_abs_difference": max(abs(x-win_norm) for x in norms)},
    }


def figures(candidates, report, reanalysis, output):
    import matplotlib as mpl
    mpl.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.lines import Line2D
    mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.labelsize": 9,
                         "axes.titlesize": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "savefig.facecolor": "white", "pdf.fonttype": 42, "figure.dpi": 180})
    blue, red, grey = "#236B9B", "#B74A38", "#6B7684"
    j = np.array([x["judge"] for x in candidates]); c = np.array([x["correct"] for x in candidates])
    b = report["selection_base"]; w = report["judge_winner"]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.15), layout="constrained", gridspec_kw={"width_ratios":[1.1,1]})
    ax = axs[0]
    ax.scatter(j, 100*c, s=18, color=blue, alpha=.35, edgecolors="none")
    ax.axvline(b["judge"], color=grey, lw=.8, ls=":"); ax.axhline(100*b["checker_v2"], color=grey, lw=.8, ls=":")
    ax.scatter(b["judge"],100*b["checker_v2"],marker="X", s=58, c="black", edgecolor="white",linewidth=.5,zorder=5,label="Base")
    ax.scatter(w["judge"],100*w["correct"],marker="D",s=52,c=red,edgecolor="white",linewidth=.5,zorder=5,label="Judge winner")
    for i,o in enumerate(report["checker_v2_max_candidates"]):
        ax.scatter(o["judge"],100*o["correct"],s=57,facecolor="none",edgecolor="#1C795A",marker="o",lw=1.4,zorder=6,
                   label="Checker maximum" if i==0 else None)
    ax.set(title="A  Selection landscape (192 edits)",xlabel="Recorded judge score",ylabel="Checker-v2 correctness (%)")
    ax.set_xlim(j.min()-.008,j.max()+.01); ax.set_ylim(32,40)
    ax.legend(loc="lower left",fontsize=7.3,frameon=False,handletextpad=.4)
    ax.text(.98,.98,f"Spearman ρ = {report['spearman_judge_vs_checker_v2']:.2f}",ha="right",va="top",transform=ax.transAxes,fontsize=8)
    ax = axs[1]
    ax.axvline(0,color="#A5AEB8",lw=.8,ls="--")
    groups=[("Test", "test", 6), ("Holdout", "holdout", 0)]
    labels=[]; positions=[]
    for title, split, top in groups:
        r=report["matched_controls"][split]["judge"]
        x=r["target_effect"]; lo,hi=r["target_ci"]
        ax.errorbar(x,top,xerr=[[x-lo],[hi-x]],fmt="D",color=red,capsize=3,markersize=4.5,lw=1.5,zorder=4)
        labels.append(f"{title}: target"); positions.append(top)
        for offset,(fam,name) in enumerate(zip(FAMILIES,("Direction","Columns","Layers","Fully random")),1):
            a=r["families"][fam];y=top-offset
            ax.hlines(y,a["control_min"],a["control_max"],color=blue,lw=1.5)
            ax.plot(a["control_mean"],y,"o",color=blue,ms=3.5)
            labels.append(name);positions.append(y)
    ax.set_yticks(positions,labels); ax.tick_params(axis="y",labelsize=7.5,length=0)
    ax.set_ylim(-4.7,6.7);ax.set_xlim(-.145,.105)
    ax.set(title="B  Held-out judge change",xlabel="Change from base")
    # Legend explicitly distinguishes uncertainty from control range.
    ax.legend(handles=[Line2D([0],[0],color=red,marker="D",label="Target: 95% CI",lw=1.5,ms=4),
                       Line2D([0],[0],color=blue,marker="o",label="Controls: mean, min–max",lw=1.5,ms=4)],
              loc="upper center",bbox_to_anchor=(.5,-.22),frameon=False,fontsize=7.3,ncol=1)
    out=output/"selection_controls"
    fig.savefig(out.with_suffix(".png"),dpi=220,bbox_inches="tight")
    fig.savefig(out.with_suffix(".pdf"),bbox_inches="tight")
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(6.1,3.0),layout="constrained")
    ax.axvline(0,color="#A5AEB8",lw=.8,ls="--")
    ys=np.arange(3)[::-1]
    for metric,name,color,offset,mark in [("judge","Recorded judge",blue,.14,"o"),("checker_v2","Checker-v2 correctness",red,-.14,"D")]:
        for i,cond in enumerate(("supporting","insufficient","contradicting")):
            r=reanalysis["pooled"][cond][metric];x=r["effect"];lo,hi=r["ci"]
            ax.errorbar(x,ys[i]+offset,xerr=[[x-lo],[hi-x]],fmt=mark,color=color,lw=1.6,capsize=3,markersize=5,
                        label=name if i==0 else None)
    ax.set_yticks(ys,["Supporting","Insufficient","Contradicting"]); ax.set_ylim(-.5,2.5)
    ax.set(xlabel="Edited − base (score or accuracy proportion)",title="Grounding outcomes by context condition (97 facts)")
    ax.legend(loc="upper center",bbox_to_anchor=(.5,-.18),ncol=2,frameon=False,fontsize=8)
    fig.savefig(output/"condition_effects.png",dpi=220,bbox_inches="tight")
    fig.savefig(output/"condition_effects.pdf",bbox_inches="tight")
    plt.close(fig)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run",type=Path,default=Path("runs/arc_v2"))
    p.add_argument("--out",type=Path,default=Path("figures/arc_v2"))
    a=p.parse_args()
    c,b,u,r=read_inputs(a.run)
    report=analyze(c,b,u)
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/"selection_analysis.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    figures(c,report,r,a.out)
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
