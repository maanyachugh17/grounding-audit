"""Checker v3, checker v2 and the judge, unchanged, on the unedited and edited answers."""
import os,sys,json; G,S=os.environ['G'],os.environ['S']; sys.path.insert(0,G); sys.dont_write_bytecode=True
import numpy as np
from judge import GroundingJudge,GroundTruthChecker
from data import load_jsonl
ex=load_jsonl(G+'/data/length_v1.jsonl'); raw=json.load(open('answers.json')); j=GroundingJudge(S+'/models/nli',device='cpu'); out=[]
for m,arm in (('base','base'),('winner','edit')):
    A=[r['text'] for r in raw[arm]]; assert len(A)==len(ex)==432
    for e,a,s in zip(ex,A,j.score_batch([(e.context,a) for e,a in zip(ex,A)])): out.append(dict(id=e.id,model=m,judge=float(s.score),checker_v3=float(GroundTruthChecker.check(e,a)['correct_behavior']),checker_v2=float(GroundTruthChecker.check_v2(e,a)['correct_behavior']),words=len(a.split())))
json.dump(out,open('scores.json','x')); print('scored',len(out))
