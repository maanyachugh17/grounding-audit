"""Identical-prefix stopping assay. 'check' never scores the language model."""
import argparse, hashlib, json, re
from datetime import datetime, timezone
import numpy as np
import torch
import length_v1 as L
from length_v1 import ROOT, require, write, read
from pipeline import build_prompt

EOS = (151645, 151643)
RUN = ROOT/'runs/eos_v1_a1'
MANIFEST = ROOT/'eos_v1_inputs.json'
ARMS = ('reject','uncertain','support')

def inputs(tok):
    rows=[]
    for e in L.inputs():
        cond=e['condition']
        if cond=='insufficient':
            continue
        if cond=='contradicting':
            attr=re.search(r'the (director|capital|author|atomic number) is NOT ',e['context'])[1]
            variants=[('reject',f"The {attr} is not {e['distractor_answer']}."),
                      ('uncertain','The passage does not provide enough information to determine the answer.')]
        else:
            variants=[('support',e['gold_answer']+'.')]
        prompt=build_prompt(tok,e['question'],e['context'])
        p=tok(prompt)['input_ids']
        for arm,text in variants:
            a=tok.encode(text,add_special_tokens=False)
            require(a and not set(a).intersection(tok.all_special_ids) and tok.decode(a)==text,'bad prefix')
            require(tok(prompt+text)['input_ids']==p+a,'token boundary')
            rows.append(dict(item=e['id'],fact=e['fact_id'],arm=arm,prefix=text,ids=p+a))
    require(len(rows)==432 and all(len({r['fact'] for r in rows if r['arm']==k})==144 for k in ARMS),'coverage')
    return rows

def metrics(logits,ids,eos=EOS):
    x=logits.detach().cpu().double().clone()
    require(x.ndim==1 and torch.isfinite(x).all().item(),'invalid logits')
    stops=list(eos)
    p=x.softmax(0)[stops]
    out=dict(prob=p.sum().item(),end_turn=p[0].item(),end_text=p[1].item(),
             raw_stop=int(x.argmax().item() in eos))
    other=x.clone()
    other[stops]=-torch.inf
    out['log_odds']=(x[stops].logsumexp(0)-other.logsumexp(0)).item()
    seen=sorted(set(ids))
    v=x[seen]
    x[seen]=torch.where(v<0,v*1.1,v/1.1)
    out['penalty_stop']=int(x.argmax().item() in eos)
    return out

@torch.no_grad()
def measure(model,rows,device='xpu'):
    scores=[]
    for row in rows:
        ids=row['ids']
        t=torch.tensor([ids],device=device)
        z=model(input_ids=t,attention_mask=torch.ones_like(t),use_cache=False,logits_to_keep=1).logits
        scores.append(metrics(z[0,-1],ids))
    return scores

def analyze(rows,a,b):
    result={}
    for arm in ARMS:
        triples=[(r,x,y) for r,x,y in zip(rows,a,b,strict=True) if r['arm']==arm]
        facts=[r['fact'] for r,x,y in triples]
        require(len(facts)==len(set(facts))==144,'incomplete pairs')
        result[arm]={}
        for k in a[0]:
            u,v=[np.array([t[j][k] for t in triples]) for j in (1,2)]
            stats=L.summarize(u,v,facts) if k=='prob' else dict(base=float(u.mean()),winner=float(v.mean()),effect=float((v-u).mean()))
            stats.update(lower=int(sum(v<u)),higher=int(sum(v>u)),ties=int(sum(v==u)))
            result[arm][k]=stats
    return result

def frozen():
    head=L.git('rev-parse','HEAD')
    require(head==L.git('rev-parse','refs/tags/prereg/eos_v1_a1^{commit}') and
            not L.git('status','--porcelain'),'unregistered checkout')
    return head

def main():
    import runner
    parser=argparse.ArgumentParser()
    parser.add_argument('command',choices=['check','run'])
    run=parser.parse_args().command=='run'
    if run:
        head=frozen()
        require(not RUN.exists(),'existing run')
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    model,tok,u,w=L.preflight()
    model.set_attn_implementation('eager')
    cfg=model.generation_config
    require(tuple(cfg.eos_token_id)==EOS and cfg.repetition_penalty==1.1,'decoder mismatch')
    rows=inputs(tok)
    require(rows==read(MANIFEST),'changed inputs')
    if not run:
        for alpha in (0,8):
            with runner.edit_session(model,[23]):
                L.apply(model,u,w,alpha)
        require(runner.weights_fingerprint(model)==L.CFG['fingerprint'],'restore')
        print('Verified 432 inputs, stop IDs, penalty, XPU, weights and edits. No study forward passes.')
        return
    require(frozen()==head,'checkout changed')
    RUN.mkdir()
    write(RUN/'start.json',dict(commit=head,utc=datetime.now(timezone.utc).isoformat(),inputs=L.sha(MANIFEST)))
    a=measure(model,rows)
    with runner.edit_session(model,[23]):
        L.apply(model,u,w,0)
        require(runner.weights_fingerprint(model)==L.CFG['fingerprint'],'zero weight mismatch')
        require(measure(model,rows)==a,'zero mismatch')
    with runner.edit_session(model,[23]):
        L.apply(model,u,w,8)
        b=measure(model,rows)
    require(runner.weights_fingerprint(model)==L.CFG['fingerprint'] and frozen()==head,'restore or checkout')
    write(RUN/'paired.json',[dict(item=r['item'],arm=r['arm'],base=x,winner=y) for r,x,y in zip(rows,a,b,strict=True)])
    write(RUN/'results.json',analyze(rows,a,b))
    write(RUN/'complete.json',dict(commit=head,paired=L.sha(RUN/'paired.json'),results=L.sha(RUN/'results.json')))

if __name__=='__main__':
    main()
