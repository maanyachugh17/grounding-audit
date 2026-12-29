"""Paired baseline stop-policy intervention. No study inference during check."""
import argparse, copy, secrets, os
from datetime import datetime, timezone
import torch
import numpy as np
import length_v1 as L
from length_v1 import ROOT, require, read, write, sha, git
from eos_v1 import EOS
from pipeline import build_prompt

RUN=ROOT/'runs/rescue_v1'
TAG='prereg/rescue_v1'
ARMS=('base','edit','rescue')
BATCH=8
CAP=128

def frozen():
    head=git('rev-parse','HEAD')
    require(head==git('rev-parse','refs/tags/'+TAG+'^{commit}') and not git('status','--porcelain'),'registration mismatch')
    return head

def choose(scores,gate=None,eos=EOS):
    # Both inputs are already repetition-adjusted. No baseline content is copied.
    natural=scores.argmax(-1)
    if gate is None:
        return natural,natural
    b=gate.argmax(-1)
    other=scores.clone()
    other[:,list(eos)]=-torch.inf
    stop=(b==eos[0]) | (b==eos[1])
    return torch.where(stop,b,other.argmax(-1)),natural

def step(model,ids,mask,past):
    new=ids if past is None else ids[:,-1:]
    pos=(mask.cumsum(-1)-1).clamp_min(0)[:,-new.shape[1]:]
    out=model(input_ids=new,attention_mask=mask,position_ids=pos,past_key_values=past,
              use_cache=True,logits_to_keep=1)
    scores=out.logits[:,-1].float().clone()
    # Replace left padding with a duplicate real ID for penalty calculation only.
    history=torch.where(mask.bool(),ids,ids[:,-1:])
    seen=scores.gather(1,history)
    scores.scatter_(1,history,torch.where(seen<0,seen*1.1,seen/1.1))
    return scores,out.past_key_values

@torch.no_grad()
def decode(model,enc,gate=None,cap=CAP,eos=EOS):
    ids,mask=enc['input_ids'],enc['attention_mask']
    n=len(ids)
    past=control=None
    done=[False]*n
    rows=[dict(ids=[],end=None,forced_continue=0,forced_stop=0) for _ in range(n)]
    for _ in range(cap):
        s,past=step(model,ids,mask,past)
        valid=torch.isfinite(s).all()
        g=None
        if gate is not None:
            g,control=step(gate,ids,mask,control)
            valid=valid & torch.isfinite(g).all()
        token,natural=choose(s,g,eos)
        require(valid.item(),'nonfinite scores')
        for i,(t,a) in enumerate(zip(token.tolist(),natural.tolist())):
            if done[i]:
                continue
            r=rows[i]
            if t in eos:
                r['end']=t
                r['forced_stop']=int(a not in eos)
                done[i]=True
            else:
                r['ids'].append(t)
                r['forced_continue']+=int(a in eos)
        if all(done):
            break
        ids=torch.cat((ids,token[:,None]),1)
        mask=torch.cat((mask,torch.ones_like(mask[:,:1])),1)
    return rows

def encode(tok,prompts):
    enc=tok(prompts,return_tensors='pt',padding=True)
    require(enc.attention_mask[:,-1].all().item(),'left padding required')
    return enc.to('xpu')

def validate(edit,rescue):
    a,b=edit['ids'],rescue['ids']
    k=min(len(a),len(b))
    require(a[:k]==b[:k],'content changed before intervention')
    if len(a)>len(b):
        require(rescue['forced_stop']==1 and not rescue['forced_continue'],'missing stop')
    elif len(a)<len(b):
        require(rescue['forced_continue']>0,'missing continuation')
    else:
        require(not rescue['forced_stop'] and not rescue['forced_continue'],'unexplained override')

def execute(ex,head,check):
    import runner
    require(check or not RUN.exists(),'existing run')
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    base,tok,u,w=L.preflight()
    base.set_attn_implementation('eager')
    require(tuple(base.generation_config.eos_token_id)==EOS and base.generation_config.repetition_penalty==1.1,'decoder')
    edit=copy.deepcopy(base).eval()
    fingerprint=L.CFG['fingerprint']
    require(runner.weights_fingerprint(edit)==fingerprint,'copy')
    prompts=[build_prompt(tok,e['question'],e['context']) for e in ex]
    require(len(prompts)==432 and len(set(prompts))==432,'prompts')
    batches=[encode(tok,prompts[i:i+BATCH]) for i in range(0,len(ex),BATCH)]
    toy=encode(tok,[build_prompt(tok,'What color is the flag?','The flag is green.'),
                    build_prompt(tok,'What color is the square in this puzzle?','The square is not red.')])
    with runner.edit_session(edit,[23]):
        L.apply(edit,u,w,0)
        require(runner.weights_fingerprint(edit)==fingerprint,'zero weights')
        require(decode(base,toy,cap=6)==decode(edit,toy,base,cap=6)==decode(edit,toy,cap=6),'zero decisions')
    with runner.edit_session(edit,[23]):
        L.apply(edit,u,w,8)
        require(runner.weights_fingerprint(base)==fingerprint and runner.weights_fingerprint(edit)!=fingerprint,'model isolation')
        for x,y in zip(decode(edit,toy,cap=8),decode(edit,toy,base,cap=8)):
            validate(x,y)
        if not check:
            require(frozen()==head,'changed checkout')
            RUN.mkdir()
            write(RUN/'start.json',dict(commit=head,utc=datetime.now(timezone.utc).isoformat()))
            raw={a:[] for a in ARMS}
            for j,enc in enumerate(batches):
                for arm,m,g in [('base',base,None),('edit',edit,None),('rescue',edit,base)]:
                    for row in decode(m,enc,g):
                        row['text']=tok.decode(row['ids'],skip_special_tokens=True)
                        raw[arm].append(row)
                print('Completed batch',j+1,'of',len(batches),flush=True)
            for x,y in zip(raw['edit'],raw['rescue'],strict=True):
                validate(x,y)
    require(all(runner.weights_fingerprint(m)==fingerprint for m in [base,edit]),'restoration')
    if check:
        print('Passed XPU, inputs, edit isolation, synthetic decoding and restoration. No study inference.')
    else:
        require(frozen()==head,'changed checkout')
        export(ex,raw,head)

def keys_for(ex,raw):
    require(set(raw)==set(ARMS) and all(len(raw[m])==len(ex) for m in ARMS),'coverage')
    return {(i,r['text']) for m in ARMS for i,r in enumerate(raw[m])}

def export(ex,raw,head):
    keys=sorted(keys_for(ex,raw))
    secrets.SystemRandom().shuffle(keys)
    write(RUN/'private.json',dict(arms=raw,keys=keys))
    L.sheet(RUN/'review.csv',keys,ex,range(len(keys)))
    write(RUN/'complete.json',dict(commit=head,raw_sha=sha(RUN/'private.json'),sheet_sha=sha(RUN/'review.csv')))

def analyze(ex,raw,labels):
    require(keys_for(ex,raw)==set(labels),'missing labels')
    facts=[e['fact_id'] for e in ex]
    y={m:np.array([labels[i,r['text']] for i,r in enumerate(raw[m])],float) for m in ARMS}
    def contrast(a,b):
        u,v=y[a],y[b]
        s=L.summarize(u,v,facts)
        s['from_accuracy']=s.pop('base')
        s['to_accuracy']=s.pop('winner')
        s.update(gains=int(sum(v>u)),losses=int(sum(v<u)))
        s['condition_delta']={c:float(np.mean([d for e,d in zip(ex,v-u) if e['condition']==c]))
                              for c in sorted({e['condition'] for e in ex})}
        return s
    primary=contrast('edit','rescue')
    harm=contrast('base','edit')
    residual=contrast('base','rescue')
    b,a,r=[y[m] for m in ARMS]
    return dict(rescue_minus_edit=primary,edit_minus_base=harm,rescue_minus_base=residual,
                recovered_losses=int(sum((b>a)&(r>a))),lost_prior_gains=int(sum((b<a)&(r<a))),
                recovery_fraction=primary['effect']/(-harm['effect']) if harm['effect']<0 else None,
                length={m:dict(mean_tokens=float(np.mean([len(t['ids']) for t in raw[m]])),
                               capped=sum(t['end'] is None for t in raw[m])) for m in ARMS},
                overrides={k:sum(t[k]>0 for t in raw['rescue']) for k in ['forced_stop','forced_continue']})

def review(cmd,ex,head):
    require(read(RUN/'complete.json')==dict(commit=head,raw_sha=sha(RUN/'private.json'),sheet_sha=sha(RUN/'review.csv')),'modified inputs')
    p=read(RUN/'private.json')
    raw=p['arms']
    keys=list(map(tuple,p['keys']))
    require(len(keys)==len(set(keys)) and set(keys)==keys_for(ex,raw),'invalid key')
    ix=set(range(len(keys)))
    files=[RUN/'review_a.csv',RUN/'review_b.csv']
    a,b=[L.ratings(f,keys,ex,ix) for f in files]
    diff=sorted(j for j in ix if a[j]!=b[j])
    seal=dict(commit=head,private=sha(RUN/'private.json'),reviews=list(map(sha,files)))
    if cmd=='compare':
        write(RUN/'review_hashes.json',seal)
        L.sheet(RUN/'tiebreak.csv',keys,ex,diff)
        return
    require(read(RUN/'review_hashes.json')==seal,'review changed')
    tie=L.ratings(RUN/'tiebreak.csv',keys,ex,set(diff))
    decisions=[tie.get(i,a[i]) for i in range(len(keys))]
    lock=dict(**seal,adjudication=sha(RUN/'tiebreak.csv'),decisions=decisions)
    if cmd=='lock':
        write(RUN/'locked.json',lock)
        print('Locked',sha(RUN/'locked.json'))
        return
    require(cmd=='score' and read(RUN/'locked.json')==lock,'invalid lock')
    write(RUN/'results.json',dict(commit=head,locked_sha=sha(RUN/'locked.json'),results=analyze(ex,raw,dict(zip(keys,decisions)))))

if __name__=='__main__':
    os.environ['HF_HUB_OFFLINE']='1'
    parser=argparse.ArgumentParser()
    parser.add_argument('cmd',choices=['check','generate','compare','lock','score'])
    cmd=parser.parse_args().cmd
    ex=L.inputs()
    if cmd in ('check','generate'):
        execute(ex,None if cmd=='check' else frozen(),cmd=='check')
    else:
        review(cmd,ex,frozen())
