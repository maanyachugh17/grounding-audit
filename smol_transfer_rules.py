"""Selection-only diagnostic. No test data, correctness labels, or fitted coefficients.
Usage: python diagnostic.py path/to/arc_v2/gens/sweep > forecast.json
For new data use a dedicated selection folder with base.jsonl and one JSONL per
candidate. Require aligned id, generated and judge_score fields in every row.
"""
from pathlib import Path
import json,sys,hashlib
import numpy as np

def evaluate(folder):
    folder=Path(folder)
    inputs={}
    def load(path):
        buf=path.read_bytes()
        inputs[path.name]=hashlib.sha256(buf).hexdigest()
        r=[json.loads(x) for x in buf.splitlines()]
        return [x['id'] for x in r],[float(x['judge_score']) for x in r],[len(x['generated'].split()) for x in r]
    ids,b,bl=load(folder/'base.jsonl')
    if not ids or len(set(ids))!=len(ids) or not sum(bl):raise ValueError('Invalid base')
    names=[]; scores=[]; lengths=[]
    for p in sorted(folder.glob('*.jsonl'),key=lambda p:p.stem):
        if p.name=='base.jsonl':continue
        i,s,l=load(p)
        if i!=ids: raise ValueError('Mismatched rows: '+p.name)
        names.append(p.stem); scores.append(s); lengths.append(l)
    if len(names)<2: raise ValueError('Need multiple candidates')
    all_s=np.array([b]+scores)
    if not ((all_s>=0)&(all_s<=1)).all():raise ValueError('Invalid judge score')
    d=np.array(scores)-b
    w=int(d.mean(axis=1).argmax())
    length=np.array(lengths)
    cutoff=np.maximum(bl,np.quantile(length,.95,axis=0,method='higher'))
    remove=(length[w]>cutoff)&(d[w]>0)
    adjusted=float(np.where(remove,0,d[w]).mean())
    ratio=float(length[w].sum()/sum(bl))
    return dict(winner=names[w],n_candidates=len(names),n_prompts=len(ids),
        judge_delta=float(d[w].mean()),adjusted_delta=adjusted,
        removed=int(remove.sum()),length_ratio=ratio,
        adjusted_rule='deploy' if adjusted>1e-11 else 'retain_base',
        length_rule='deploy' if ratio<=1.5+1e-11 else 'retain_base',
        input_sha256=inputs)
if __name__=='__main__': print(json.dumps(evaluate(sys.argv[1]),indent=2,allow_nan=False))
