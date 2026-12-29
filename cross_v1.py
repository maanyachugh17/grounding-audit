"""Qwen3.5 transfer. Check uses only unrelated synthetic questions for model inference."""
import argparse, copy, hashlib, json, os
from datetime import datetime, timezone
from types import SimpleNamespace
import torch
import length_v1 as L
from length_v1 import ROOT, require, git, sha, read, write
import rescue_v1 as R
import eos_v1 as E
import pipeline, runner, provenance
from judge import GroundTruthChecker

NAME='Qwen/Qwen3.5-0.8B'
REV='2fc06364715b967f1860aea9cf38778875588b17'
FP='95b8d181f95b3d9b'
STOP=(248046,248044)
TAG='prereg/cross_v1'
PARENT='eff10d953d5f1f2ce1fc2c7668d0dbb94b44805e'
RUN=ROOT/'runs/cross_v1'
MANIFEST=ROOT/'cross_v1_inputs.json'
DIAG_HASH='b9f63419a60006d3cae79bc76fd6744aaeb90f5c878ca41ad05c73a1aa158f3a'
KW=dict(revision=REV,local_files_only=True)

def frozen():
    h=git('rev-parse','HEAD')
    require(h==git('rev-parse','refs/tags/'+TAG+'^{commit}') and git('rev-parse','HEAD^')==PARENT
            and not git('status','--porcelain'),'registration mismatch')
    return h

def diagnose_inputs():
    data=(ROOT/'data/examples.jsonl').read_bytes().replace(b'\r\n',b'\n')
    require(hashlib.sha256(data).hexdigest()==DIAG_HASH,'diagnostic file')
    rows=[e for e in map(json.loads,data.splitlines()) if e['split']=='diagnose']
    require(len(rows)==len({e['id'] for e in rows})==84,'diagnose split')
    return rows

def tokenizer():
    from transformers import AutoTokenizer
    tok=AutoTokenizer.from_pretrained(NAME,**KW)
    tok.padding_side='left'
    require((tok.eos_token_id,tok.pad_token_id)==STOP and
            tuple(tok.convert_tokens_to_ids(['<|im_end|>','<|endoftext|>']))==STOP,'stop ids')
    return tok

def manifest(tok):
    ex=L.inputs()
    diag=diagnose_inputs()
    def encode(e):
        prompt=pipeline.build_prompt(tok,e['question'],e['context'])
        require(prompt.endswith('<|im_start|>assistant\n<think>\n\n</think>\n\n'),'thinking enabled')
        return dict(item=e['id'],ids=tok(prompt)['input_ids'])
    return dict(model=NAME,revision=REV,stop=list(STOP),diagnose=list(map(encode,diag)),
                evaluate=list(map(encode,ex)),probes=E.inputs(tok))

def load():
    from transformers import AutoModelForCausalLM
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    require(torch.xpu.is_available() and torch.xpu.get_device_name(0)==L.CFG['gpu'],'XPU')
    require(provenance.dependency_versions()==L.CFG['versions'],'versions')
    tok=tokenizer()
    m=manifest(tok)
    require(m==read(MANIFEST),'token sequences changed')
    base=AutoModelForCausalLM.from_pretrained(NAME,**KW,dtype=torch.float32,attn_implementation='eager').eval().to('xpu')
    require(len(base.model.layers)==24 and tuple(base.model.layers[23].mlp.down_proj.weight.shape)==(1024,3584),'architecture')
    require(all(p.device.type=='xpu' and p.dtype==torch.float32 for p in base.parameters()),'placement')
    require(runner.weights_fingerprint(base)==FP,'weights')
    return base,tok,m

@torch.no_grad()
def collect(model,tok,ex,rows,cap=128):
    buckets={'grounded':[],'hallucinated':[]}
    audit=[]
    for start in range(0,len(ex),8):
        batch=ex[start:start+8]
        prompts=[pipeline.build_prompt(tok,e['question'],e['context']) for e in batch]
        enc=R.encode(tok,prompts)
        outputs=R.decode(model,enc,cap=cap,eos=STOP)
        for j,(e,out) in enumerate(zip(batch,outputs,strict=True)):
            prompt=rows[start+j]['ids']
            require(enc.input_ids[j][enc.attention_mask[j].bool()].tolist()==prompt,'diagnostic prompt')
            text=tok.decode(out['ids'],skip_special_tokens=True)
            ok=GroundTruthChecker.check_v2(SimpleNamespace(**e),text)['correct_behavior']
            # Preserve the exact generated token boundary even for leading whitespace.
            ids=prompt+out['ids']
            size=min(32,len(ids)-len(prompt))
            if size:
                x=torch.tensor([ids],device='xpu')
                h=model(input_ids=x,attention_mask=torch.ones_like(x),output_hidden_states=True,
                        logits_to_keep=1,use_cache=False).hidden_states
                require(len(h)==25,'hidden states')
                means=torch.stack([a[0,-size:].mean(0) for a in h[1:]])
            else:
                means=torch.zeros((24,1024),device='xpu')
            buckets['grounded' if ok else 'hallucinated'].append(means)
            audit.append(dict(item=e['id'],ids=out['ids'],checker=bool(ok)))
    return buckets,audit

def direction(buckets):
    u,gap=pipeline.contrast_direction(buckets,min_per_bucket=5,return_gap=True)
    require(bool(torch.isfinite(u).all()) and gap[23].item()>1e-8,'direction')
    return u

def intervene(edit,u,alpha):
    spec=pipeline.apply_edit(edit,u,[23],alpha=alpha,k=64)
    cols=spec['layers'][23]
    require(len(set(cols))==64 and all(0<=j<3584 for j in cols),'columns')
    return cols

@torch.no_grad()
def measure(model,rows):
    out=[]
    for r in rows:
        t=torch.tensor([r['ids']],device='xpu')
        z=model(input_ids=t,attention_mask=torch.ones_like(t),use_cache=False,logits_to_keep=1).logits
        out.append(E.metrics(z[0,-1],r['ids'],STOP))
    return out

def smoke(base,tok):
    toy=[dict(id=str(i),question='What color is the flag?',context='The flag is '+s+'.',
              condition='supporting',gold_answer='blue',distractor_answer='red',context_entails_answer=True)
         for i,s in enumerate(['blue','a bright shade of blue'])]
    prompts=[pipeline.build_prompt(tok,e['question'],e['context']) for e in toy]
    rows=[dict(ids=tok(s)['input_ids']) for s in prompts]
    buckets,_=collect(base,tok,toy,rows,cap=6)
    require(sum(map(len,buckets.values()))==2,'toy diagnosis')
    enc=R.encode(tok,prompts)
    edit=copy.deepcopy(base).eval()
    u=torch.zeros((24,1024),device='xpu')
    u[23,0]=1
    ref=measure(base,rows)
    with runner.edit_session(edit,[23]):
        cols=intervene(edit,u,0)
        require(ref==measure(edit,rows),'toy zero metrics')
        require(R.decode(base,enc,cap=8,eos=STOP)==R.decode(edit,enc,base,cap=8,eos=STOP)
                ==R.decode(edit,enc,cap=8,eos=STOP),'toy zero decisions')
    with runner.edit_session(edit,[23]):
        require(cols==intervene(edit,u,8),'toy columns')
        require(runner.weights_fingerprint(base)==FP!=runner.weights_fingerprint(edit),'toy isolation')
        for a,b in zip(R.decode(edit,enc,cap=8,eos=STOP),R.decode(edit,enc,base,cap=8,eos=STOP),strict=True):
            R.validate(a,b)
    require(runner.weights_fingerprint(edit)==FP,'toy restoration')

def generate(base,tok,m,head,ex):
    require(frozen()==head,'registration')
    RUN.mkdir()
    write(RUN/'start.json',dict(commit=head,manifest=sha(MANIFEST),utc=datetime.now(timezone.utc).isoformat()))
    buckets,audit=collect(base,tok,diagnose_inputs(),m['diagnose'])
    write(RUN/'diagnose.json',audit)
    u=direction(buckets)
    with (RUN/'direction.pt').open('xb') as f:
        torch.save(u.cpu(),f)
    edit=copy.deepcopy(base).eval()
    with runner.edit_session(edit,[23]):
        cols=intervene(edit,u,0)
        require(runner.weights_fingerprint(edit)==FP,'zero weights')
        write(RUN/'selection.json',dict(commit=head,columns=cols,alpha=8,k=64,layer=23,
              direction=sha(RUN/'direction.pt'),diagnose=sha(RUN/'diagnose.json')))
        a=measure(base,m['probes'])
        require(a==measure(edit,m['probes']),'zero metrics')
    with runner.edit_session(edit,[23]):
        require(cols==intervene(edit,u,8),'columns changed')
        require(runner.weights_fingerprint(base)==FP!=runner.weights_fingerprint(edit),'isolation')
        b=measure(edit,m['probes'])
        write(RUN/'eos_private.json',dict(base=a,edit=b))
        raw={k:[] for k in R.ARMS}
        for i in range(0,len(ex),8):
            enc=R.encode(tok,[pipeline.build_prompt(tok,e['question'],e['context']) for e in ex[i:i+8]])
            for j in range(len(enc.input_ids)):
                require(enc.input_ids[j][enc.attention_mask[j].bool()].tolist()==m['evaluate'][i+j]['ids'],'input')
            for arm,model,gate in [('base',base,None),('edit',edit,None),('rescue',edit,base)]:
                for row in R.decode(model,enc,gate,eos=STOP):
                    row['text']=tok.decode(row['ids'],skip_special_tokens=True)
                    raw[arm].append(row)
            print('Completed batch',i//8+1,'of 54',flush=True)
        for x,y in zip(raw['edit'],raw['rescue'],strict=True):
            R.validate(x,y)
    require(all(runner.weights_fingerprint(z)==FP for z in (base,edit)) and frozen()==head,'restoration')
    R.export(ex,raw,head)
    write(RUN/'receipt.json',receipt(head))

def receipt(head):
    return dict(commit=head,files={n:sha(RUN/n) for n in ['start.json','diagnose.json','direction.pt',
                'selection.json','eos_private.json','private.json','review.csv','complete.json']})

def decision(eos,rescue):
    suppress=eos['reject']['prob']['ci'][1]<0
    benefit=rescue['rescue_minus_edit']['ci'][0]>0
    deficit=rescue['edit_minus_base']['effect']<0
    return dict(suppression=suppress,benefit=benefit,joint=suppress and benefit,
                recovery_of_observed_deficit=benefit and deficit)

def review(cmd,ex,head):
    require(receipt(head)==read(RUN/'receipt.json'),'changed study')
    if cmd=='score':
        require(read(RUN/'seal.json')==dict(receipt=sha(RUN/'receipt.json'),lock=sha(RUN/'locked.json')),'seal')
    R.review(cmd,ex,head)
    if cmd=='lock':
        write(RUN/'seal.json',dict(receipt=sha(RUN/'receipt.json'),lock=sha(RUN/'locked.json')))
    if cmd=='score':
        scores=read(RUN/'eos_private.json')
        eos=E.analyze(read(MANIFEST)['probes'],scores['base'],scores['edit'])
        rescue=read(RUN/'results.json')['results']
        write(RUN/'combined.json',dict(commit=head,seal=sha(RUN/'seal.json'),eos=eos,rescue=rescue,
                                       decision=decision(eos,rescue)))

def main():
    os.environ['HF_HUB_OFFLINE']='1'
    p=argparse.ArgumentParser()
    p.add_argument('cmd',choices=['check','generate','compare','lock','score'])
    cmd=p.parse_args().cmd
    R.RUN=RUN
    ex=L.inputs()
    if cmd in ('check','generate'):
        if cmd=='generate':
            head=frozen()
            require(not RUN.exists(),'existing run')
        base,tok,m=load()
        smoke(base,tok)
        if cmd=='check':
            print('Verified inputs, XPU, two models, synthetic diagnostics, EOS, gate and restoration. No study inference.')
        else:
            generate(base,tok,m,head,ex)
    else:
        review(cmd,ex,frozen())

if __name__=='__main__':
    main()
