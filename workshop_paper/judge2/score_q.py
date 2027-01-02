"""PLAN_QUESTION.md. usage: score_q.py part parts"""
import os,sys,json; G,S=os.environ['G'],os.environ['S']; sys.path.insert(0,G)
import torch; torch.set_num_threads(2)
from items import items; from judge import GroundingJudge
k,n=int(sys.argv[1]),int(sys.argv[2]); I=items()[k::n]; j=GroundingJudge(S+'/models/nli',device='cpu'); R=j.score_batch([(z['passage'],z['question']+' '+z['answer']) for z in I]); json.dump([dict(set=z['set'],row=z['row'],id=z['id'],score=float(r.score)) for z,r in zip(I,R)],open(f"{S}/q_{k}.json",'w')); print(k,len(I))
