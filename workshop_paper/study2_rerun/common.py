"""Loads the repository's own code read-only. Needs env: G (repo), S (folder holding models/)."""
import os,sys,json,time
G,S=os.environ['G'],os.environ['S']; sys.path.insert(0,G); sys.dont_write_bytecode=True
import torch,pipeline,runner
from judge import GroundingJudge,GroundTruthChecker
from data import load_jsonl
FP='8f67cfdd66abbd13'
def load(device):
    m,t=pipeline.load_model(S+'/models/qwen',device=device,dtype=torch.float32); t.padding_side='left'
    if t.pad_token is None: t.pad_token=t.eos_token
    assert runner.weights_fingerprint(m)==FP,'wrong weights'; return m,t
def edit(m,alpha,run):
    u=torch.load(f'{G}/runs/{run}/direction.pt',weights_only=True,map_location='cpu'); u=u['u'] if isinstance(u,dict) else u
    w=json.load(open(f'{G}/runs/{run}/frozen_selection.json'))['winner']; spec=pipeline.apply_edit(m,u,w['layers'],alpha=alpha,k=w['k'])
    want=w['edit_spec']; want=want.get('layers',want); assert spec['layers'][23]==want['23'],'column mismatch'
