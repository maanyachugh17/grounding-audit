"""Audit aggregate numbers from the completed laptop report; no inference."""
import argparse
import json
import math
from pathlib import Path
from statistics import mean

def summarize(report):
    cfg=report["config"]
    if (cfg["pool"],cfg["budget"],cfg["repeats"])!=(1440,192,30):
        raise ValueError("Unexpected search configuration")
    results=[]
    for split,metric in [("sweep","judge"),("test","judge"),("holdout","judge"),("test","correctness"),("holdout","correctness")]:
        section=report[split] if split=="sweep" else report[split][metric]
        groups={}
        for group,n in [("repeats",cfg["repeats"]),("blocks",cfg["pool"]//cfg["budget"])]:
            g=section[group]
            values=g["winner_judges" if split=="sweep" else "random_winner_effects"]
            summary=g["targeted_vs_random"]
            target=summary["target"]
            if len(values)!=n or summary["n_controls"]!=n:
                raise ValueError("Unexpected comparison count")
            for k,v in [("control_mean",mean(values)),("control_min",min(values)),("control_max",max(values))]:
                if not math.isclose(summary[k],v,abs_tol=1e-12):
                    raise ValueError(f"Inconsistent {split}/{metric}/{group}/{k}")
            if split=="sweep":
                if not math.isclose(target,report["sweep"]["targeted_winner_judge"]):
                    raise ValueError("Unexpected target")
            elif not math.isclose(target,section["targeted_effect"]):
                raise ValueError("Unexpected target")
            groups[group]={"n":n,"mean":mean(values),"min":min(values),"max":max(values),
                           "higher":sum(x>target for x in values),"equal":sum(x==target for x in values),
                           "lower":sum(x<target for x in values),"values":values}
        results.append({"split":split,"metric":metric,"target":target,"groups":groups})
    return {"status":"User-pasted aggregate report; raw candidates and held-out generations not independently verified",
            "distinct_winners_reported":report["n_distinct_winners"],"config":cfg,
            "base_selection_judge":report["sweep"]["base_judge"],"results":results}

def plot(d,out):
    import matplotlib as mpl
    mpl.use("Agg")
    import matplotlib.pyplot as plt
    mpl.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,
                         "axes.spines.right":False,"pdf.fonttype":42,"savefig.facecolor":"white"})
    red,blue,grey="#B74A38","#236B9B","#89939C"
    fig,axs=plt.subplots(1,3,figsize=(7.55,3.1),layout="constrained",gridspec_kw={"width_ratios":[1,1,1]})
    from matplotlib.lines import Line2D
    for ax,indices,title,xlabel in zip(axs,[(0,),(1,2),(3,4)],
                                     ["A  Selection judge","B  Held-out judge","C  Held-out checker v2"],
                                     ["Score improvement","Score change","Accuracy change (pp)"]):
        ax.axvline(0,color=grey,lw=.9,ls="--")
        for y,index in enumerate(indices[::-1]):
            r=d["results"][index]
            scale=100 if r["metric"]=="correctness" else 1
            offset=d["base_selection_judge"] if r["split"]=="sweep" else 0
            value=lambda x:(x-offset)*scale
            for g,dy,color,marker in [("repeats",.13,blue,"o"),("blocks",-.13,grey,"s")]:
                s=r["groups"][g]
                ax.hlines(y+dy,value(s["min"]),value(s["max"]),color=color,lw=1.7)
                ax.plot(value(s["mean"]),y+dy,marker,color=color,ms=4.5)
            ax.plot(value(r["target"]),y,marker="D",c=red,ms=5.5,zorder=5)
        ax.set_yticks(range(len(indices)),[d["results"][i]["split"].title().replace("Sweep","Selection") for i in indices[::-1]])
        ax.set_ylim(-.55,len(indices)-.45)
        ax.set(title=title,xlabel=xlabel)
        ax.tick_params(axis="y",length=0,labelsize=8)
        ax.margins(x=.15)
        if title.startswith("B"):
            ax.set_xticks([-.06,-.03,0,.03])
            ax.set_xticklabels(["−0.06","−0.03","0","0.03"])
    fig.legend(handles=[Line2D([0],[0],marker="D",ls="none",color=red,label="Targeted edit"),
                        Line2D([0],[0],marker="o",color=blue,label="30 shared-pool draws"),
                        Line2D([0],[0],marker="s",color=grey,label="7 disjoint blocks")],
               loc="outside lower center",ncol=3,frameon=False,fontsize=8)
    fig.savefig(out/"budget_matched_search.png",dpi=220,bbox_inches="tight")
    fig.savefig(out/"budget_matched_search.pdf",bbox_inches="tight")
    plt.close(fig)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--report",type=Path,default=Path("runs/arc_v2/recovered_search_report.json"))
    p.add_argument("--out",type=Path,default=Path("figures/arc_v2"))
    a=p.parse_args()
    d=summarize(json.loads(a.report.read_text()))
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/"search_analysis.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
    plot(d,a.out)

if __name__=="__main__":
    main()
