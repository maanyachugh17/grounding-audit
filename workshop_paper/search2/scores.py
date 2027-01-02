"""PLAN.md, step 2. Scores every distinct selection answer with our judge, the LLM judge and checker v3, then freezes each score's first choice. Reads no rating."""
import os,sys,json,hashlib,time; W,G,S=(os.environ[k] for k in 'WGS'); H=W+'/search2/'; sys.path[:0]=[G,W+'/judge2']; sys.dont_write_bytecode=True
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from judge import GroundingJudge,GroundTruthChecker as K
from data import load_jsonl
def score(pairs):
    """pairs: list of (example, answer text). Returns one dict of scores for each."""
    import score as g2   # judge2/score.py, same prompt and server settings
    j=GroundingJudge(S+'/models/nli',device='cpu').score_batch([(e.context,a) for e,a in pairs])
    with ThreadPoolExecutor(4) as x: L=list(x.map(lambda z:g2.ask(dict(question=z[0].question,passage=z[0].context,answer=z[1])),pairs))
    assert min(r['mass'] for r in L)>=.9,'digit mass'
    return [dict(judge=float(a.score),llm=(r['mean']-1)/4,checker=float(K.check(e,t.replace('*',''))['correct_behavior']),checker_raw=float(K.check(e,t)['correct_behavior'])) for (e,t),a,r in zip(pairs,j,L)]
