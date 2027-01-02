"""Shared by search.py and test.py. Uses the repository's own decoder and edit code with one change, the device name."""
import os,sys; W=os.environ['W']; H=W+'/search2/'; sys.path.insert(0,W+'/study6_rerun')
from repo6 import *
import torch,json,hashlib,time,runner,pipeline,fast
fast.on()
ALPHAS,KS=(-8,-4,4,8),(32,64); NAMES=[(f'L{l}_a{a}_k{k}',l,a,k) for l in range(24) for a in ALPHAS for k in KS]; assert len(NAMES)==192   # same order as cli.py
DIRECTION='direction.pt'; sha=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
def rows(f): return [json.loads(l) for l in open(f'{G}/data/{f}.jsonl')]
def load():
    from transformers import AutoModelForCausalLM,AutoTokenizer
    P=S+'/models/qwen35'; torch.set_num_threads(1); tok=AutoTokenizer.from_pretrained(P); tok.padding_side='left'; assert (tok.eos_token_id,tok.pad_token_id)==X.STOP
    m=AutoModelForCausalLM.from_pretrained(P,dtype=torch.float32,attn_implementation='eager').eval().to('mps'); assert runner.weights_fingerprint(m)==X.FP,'wrong weights'
    return m,tok
def encs(tok,ex,bs): return [R.encode(tok,[pipeline.build_prompt(tok,e['question'],e['context']) for e in ex[i:i+bs]]) for i in range(0,len(ex),bs)]
def answer(m,tok,E):
    o=[]
    for enc in E: o+=[dict(text=tok.decode(r['ids'],skip_special_tokens=True),n=len(r['ids']),end=r['end']) for r in fast.decode(R,m,enc,128,X.STOP)]
    torch.mps.empty_cache(); return o
def edited(m,tok,E,u,l,a,k):
    with runner.edit_session(m,[l]): spec=pipeline.apply_edit(m,u,[l],alpha=a,k=k); return answer(m,tok,E),spec['layers'][l]
