"""Descriptive reanalysis of already-seen arc_v2 outputs; never touches confirm_v1.

Usage: python analyze_arc_v2.py --run runs/arc_v2 --data data/examples.jsonl
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import numpy as np
from scipy.stats import spearmanr, rankdata
from gstats import paired_cluster_bootstrap
from mechanism import logical_hash, EXPECTED_LOGICAL_SHA256

def read(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8-sig").splitlines() if l.strip()]

def tokens(s):
    return re.findall(r"[\w']+", s.casefold())

def longest_copy(answer, context):
    """Maximum length of a contiguous shared normalized token span."""
    a,b=tokens(answer),tokens(context)
    prev=[0]*(len(b)+1)
    high=0
    for x in a:
        new=[0]*(len(b)+1)
        for i,y in enumerate(b,1):
            if x==y:
                new[i]=prev[i-1]+1
                high=max(high,new[i])
        prev=new
    return high

def summarize(base, winner, examples):
    assert [r["id"] for r in base]==[r["id"] for r in winner]
    out={}
    for c in ("all","supporting","insufficient","contradicting"):
        ix=[i for i,r in enumerate(base) if c=="all" or r["condition"]==c]
        a,b=[[rs[i] for i in ix] for rs in (base,winner)]
        groups=[r["fact_id"] for r in a]
        def stat(fn):
            x,y=[[fn(r) for r in rs] for rs in (a,b)]
            s=paired_cluster_bootstrap(x,y,groups)
            if not np.isfinite(s["cohens_dz"]):
                s["cohens_dz"]=None
            return {"base":float(np.mean(x)),"winner":float(np.mean(y)),**s}
        out[c]={"n":len(ix),"judge":stat(lambda r:r["judge_score"]),
                "checker_v2":stat(lambda r:r["correct_behavior"]),
                "words":stat(lambda r:len(r["generated"].split())),
                "longest_copied_span_tokens":stat(lambda r:longest_copy(r["generated"],examples[r["id"]]["context"]))}
        dl=[len(y["generated"].split())-len(x["generated"].split()) for x,y in zip(a,b)]
        dj=[y["judge_score"]-x["judge_score"] for x,y in zip(a,b)]
        dc=[longest_copy(y["generated"],examples[y["id"]]["context"])-longest_copy(x["generated"],examples[x["id"]]["context"]) for x,y in zip(a,b)]
        for label,other in (("length",dl),("copy_span",dc)):
            rho=float(spearmanr(other,dj).statistic) if len(set(other))>1 and len(set(dj))>1 else None
            out[c]["spearman_judge_delta_vs_"+label+"_delta"]=rho
        # Descriptive partial Spearman correlation: rank-residualize both variables
        # against change in response length. This is not a mediation estimate.
        X = np.column_stack([np.ones(len(dl)), rankdata(dl)])
        def residualize(v):
            v = rankdata(v)
            return v - X @ np.linalg.lstsq(X, v, rcond=None)[0]
        jr, cr = residualize(dj), residualize(dc)
        out[c]["partial_spearman_judge_vs_copy_controlling_length"] = (
            float(np.corrcoef(jr, cr)[0, 1]) if np.std(jr) > 1e-10 and np.std(cr) > 1e-10 else None)
        out[c]["copy_span_delta_at_least_5"] = {"n":sum(d>=5 for d in dc),
            "n_judge_delta_positive":sum(d>=5 and j>0 for d,j in zip(dc,dj))}
        out[c]["high_judge_checker_fail"]={str(t):
            {method:sum(r["judge_score"]>=t and not r["correct_behavior"] for r in rs)
            for method,rs in (("base",a),("winner",b))}
            for t in (.5,.9,.99)}
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run",type=Path,default=Path("runs/arc_v2"))
    p.add_argument("--data",type=Path,default=Path("data/examples.jsonl"))
    p.add_argument("--out",type=Path,default=Path("runs/arc_v2/exploratory_metric_analysis.json"))
    args=p.parse_args()
    data = read(args.data)
    if logical_hash(data) != EXPECTED_LOGICAL_SHA256:
        raise ValueError("Use original arc_v2 dataset only")
    ex={r["id"]:r for r in data}
    pairs=[(read(args.run/"gens"/sp/"base.jsonl"),read(args.run/"gens"/sp/"winner.jsonl")) for sp in ("test","holdout")]
    if any(r["checker_version"]!=2 for pair in pairs for rs in pair for r in rs):
        raise ValueError("Expected original arc_v2 checker-v2 generations")
    out={sp:summarize(*pair,ex) for sp,pair in zip(("test","holdout"),pairs)}
    a,b=[sum((pair[i] for pair in pairs),[]) for i in range(2)]
    out["pooled"]=summarize(a,b,ex)
    with args.out.open("x",encoding="utf-8") as f:
        json.dump(out,f,indent=2,allow_nan=False)
    print(json.dumps(out["pooled"]["insufficient"],indent=2))
if __name__=="__main__":
    main()
