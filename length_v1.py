"""Prospective length experiment. Run from the registered checkout, with python -B."""
import argparse, csv, hashlib, json, os, random, re, subprocess
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import gstats, length_data

ROOT = Path(__file__).resolve().parent
RUN = ROOT / 'runs/length_v1'
TAG = 'prereg/length_v1'
CFG = json.loads((ROOT/'length_v1.json').read_bytes())
METHODS = ('base','winner')
VIEWS = ('short','long','matched')
FIELDS = ['n','question','context','answer','ok']

def require(ok,why):
    if not ok:
        raise ValueError(why)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def write(p,obj):
    with p.open('x',encoding='utf-8') as f:
        json.dump(obj,f,indent=2,allow_nan=False)

def read(p):
    return json.loads(p.read_bytes())

def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()

def inputs():
    for name,h in CFG['sha256_lf'].items():
        b=(ROOT/name).read_bytes()
        if not name.endswith('.pt'):
            b=b.replace(b'\r\n',b'\n')
        require(hashlib.sha256(b).hexdigest()==h,name)
    rows=list(map(json.loads,(ROOT/'data/length_v1.jsonl').read_bytes().splitlines()))
    require(rows==length_data.build() and len(rows)==432,'dataset mismatch')
    return rows

def frozen():
    head=git('rev-parse','HEAD')
    require(head==git('rev-parse','refs/tags/'+TAG+'^{commit}'),'wrong registration')
    require(not git('status','--porcelain','--untracked-files=no'),'tracked files changed')
    return head

def prefix(s,n):
    words=list(re.finditer(r'\S+',s))
    if n==0:
        return ''
    return s if n>=len(words) else s[:words[n-1].end()]

def representations(ids,eos,decode):
    end=next((i for i,t in enumerate(ids) if t in eos),len(ids))
    seq=ids[:end]
    require(len(seq)<=CFG['long'],'too many tokens')
    return dict(short=decode(seq[:CFG['short']]),long=decode(seq),
                tokens=len(seq),cut_short=len(seq)>CFG['short'],hit_long=end==CFG['long'])

def make_views(raw):
    require(set(raw)==set(METHODS) and len(raw['base'])==len(raw['winner']),'unpaired')
    views=[]
    for a,b in zip(raw['base'],raw['winner']):
        k=min(len(r['short'].split()) for r in (a,b))
        views.append({m:{'short':r['short'],'long':r['long'],'matched':prefix(r['short'],k)}
                      for m,r in zip(METHODS,(a,b))})
    return views

def items(views):
    keys=sorted({(i,v[m][s]) for i,v in enumerate(views) for m in METHODS for s in VIEWS})
    random.Random(CFG['shuffle']).shuffle(keys)
    return keys

def sheet(p,keys,examples,indices):
    with p.open('x',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(FIELDS)
        for j in indices:
            i,text=keys[j]
            w.writerow([j,examples[i]['question'],examples[i]['context'],text,''])

def ratings(p,keys,examples,indices):
    out={}
    with p.open(encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f)
        require(r.fieldnames==FIELDS,'columns changed')
        for row in r:
            j=int(row['n'])
            require(j in indices and j not in out and row['ok'] in ('0','1') and None not in row,'bad ID or rating')
            i,text=keys[j]
            require([row[k] for k in FIELDS[1:4]]==[examples[i]['question'],examples[i]['context'],text],'edited item')
            out[j]=int(row['ok'])
    require(set(out)==set(indices),'missing items')
    return out

def summarize(a,b,facts):
    a,b=np.array(a,float),np.array(b,float)
    result=gstats.paired_cluster_bootstrap(a,b,facts,n_boot=CFG['bootstrap'],seed=CFG['seed'])
    result.pop('cohens_dz')
    return dict(base=float(a.mean()),winner=float(b.mean()),**result,
                p_sign_flip=gstats.cluster_sign_flip_p(a,b,facts,n_perm=CFG['sign_flips'],seed=CFG['seed']))

def analyze(ex,raw,labels):
    views=make_views(raw)
    facts=[e['fact_id'] for e in ex]
    require(len(views)==len(facts) and set(labels)==set(items(views)),'unaligned')
    results={}
    effects={}
    for s in VIEWS:
        a,b=[np.array([labels[i,v[m][s]] for i,v in enumerate(views)],float) for m in METHODS]
        effects[s]=b-a
        result=summarize(a,b,facts)
        result['losses']=int(sum(a>b))
        result['gains']=int(sum(b>a))
        result['mean_words']={m:float(np.mean([len(v[m][s].split()) for v in views])) for m in METHODS}
        result['condition_effects']={c:float(np.mean([x for x,e in zip(b-a,ex) if e['condition']==c]))
                                    for c in sorted({e['condition'] for e in ex})}
        results[s]=result
    interaction=summarize(effects['long'],effects['short'],facts)
    interaction['long_delta']=interaction.pop('base')
    interaction['short_delta']=interaction.pop('winner')
    results['short_minus_long_delta']=interaction
    results['truncation']={m:dict(over_24=sum(r['cut_short'] for r in raw[m]),
        reached_128=sum(r['hit_long'] for r in raw[m]),
        shortened_for_matching=sum(v[m]['matched']!=v[m]['short'] for v in views)) for m in METHODS}
    return results

def preflight():
    import torch,runner,provenance
    from transformers import AutoModelForCausalLM,AutoTokenizer
    require(torch.xpu.is_available() and torch.xpu.get_device_name(0)==CFG['gpu'],'wrong XPU')
    require(provenance.dependency_versions()==CFG['versions'],'wrong versions')
    kw=dict(revision=CFG['revision'],local_files_only=True)
    tok=AutoTokenizer.from_pretrained(CFG['model'],**kw)
    tok.padding_side='left'
    if tok.pad_token is None:
        tok.pad_token=tok.eos_token
    model=AutoModelForCausalLM.from_pretrained(CFG['model'],torch_dtype=torch.float32,**kw).to('xpu').eval()
    require(all(p.device.type=='xpu' and p.dtype==torch.float32 for p in model.parameters()),'model placement')
    require(runner.weights_fingerprint(model)==CFG['fingerprint'],'wrong weights')
    u=torch.load(ROOT/'runs/confirm_v1/direction.pt',weights_only=True,map_location='cpu')['u']
    win=read(ROOT/'runs/confirm_v1/frozen_selection.json')['winner']
    require(win['id']=='L23_a8_k64' and (win['layers'],win['alpha'],win['k'])==([23],8,64),'wrong winner')
    return model,tok,u,win

def draw(model,tok,ex):
    import torch
    from pipeline import build_prompt
    eos=model.generation_config.eos_token_id
    eos=set(eos if isinstance(eos,list) else [eos])
    decode=lambda ids:tok.decode(ids,skip_special_tokens=True)
    rows=[]
    for split in ('test','holdout'):
        prompts=[build_prompt(tok,e['question'],e['context']) for e in ex if e['split']==split]
        for start in range(0,len(prompts),CFG['batch_size']):
            enc=tok(prompts[start:start+CFG['batch_size']],return_tensors='pt',padding=True).to('xpu')
            with torch.no_grad():
                g=model.generate(**enc,max_new_tokens=CFG['long'],do_sample=False,pad_token_id=tok.pad_token_id)
            for ids in g[:,enc['input_ids'].shape[1]:].tolist():
                rows.append(representations(ids,eos,decode))
    require(len(rows)==len(ex),'missing generations')
    return rows

def apply(model,u,w,alpha):
    import pipeline
    spec=pipeline.apply_edit(model,u,w['layers'],alpha=alpha,k=w['k'])
    require(spec['layers'][23]==w['edit_spec']['23'],'column mismatch')

def generate(ex,head):
    import runner
    require(not RUN.exists(),'run exists, refusing second launch')
    model,tok,u,w=preflight()
    require(frozen()==head,'changed registration')
    RUN.mkdir()
    write(RUN/'start.json',dict(commit=head,config=CFG,utc=datetime.now(timezone.utc).isoformat()))
    raw={'base':draw(model,tok,ex)}
    with runner.edit_session(model,[23]):
        apply(model,u,w,0)
        require(raw['base']==draw(model,tok,ex),'zero edit changed generations')
    with runner.edit_session(model,[23]):
        apply(model,u,w,8)
        raw['winner']=draw(model,tok,ex)
    require(runner.weights_fingerprint(model)==CFG['fingerprint'],'restore failed')
    write(RUN/'private.json',raw)
    keys=items(make_views(raw))
    sheet(RUN/'review.csv',keys,ex,range(len(keys)))
    write(RUN/'complete.json',dict(commit=head,raw_sha=sha(RUN/'private.json'),sheet_sha=sha(RUN/'review.csv')))
    print('Exported review.csv. Give each reviewer a separate copy.')

def review(cmd,ex,head):
    meta=read(RUN/'complete.json')
    require(meta==dict(commit=head,raw_sha=sha(RUN/'private.json'),sheet_sha=sha(RUN/'review.csv')),'inputs changed')
    raw=read(RUN/'private.json')
    keys=items(make_views(raw))
    ix=set(range(len(keys)))
    files=[RUN/'review_a.csv',RUN/'review_b.csv']
    a,b=[ratings(p,keys,ex,ix) for p in files]
    diff=sorted(j for j in ix if a[j]!=b[j])
    seal=dict(inputs=[sha(p) for p in files],commit=head,raw=meta['raw_sha'])
    if cmd=='compare':
        require(not (RUN/'tiebreak.csv').exists(),'tiebreak already issued')
        write(RUN/'review_hashes.json',seal)
        sheet(RUN/'tiebreak.csv',keys,ex,diff)
        print('Resolve the blinded tiebreak.csv rows before locking.')
        return
    require(read(RUN/'review_hashes.json')==seal,'reviews changed')
    t=ratings(RUN/'tiebreak.csv',keys,ex,set(diff))
    decisions=[t.get(j,a[j]) for j in range(len(keys))]
    lock=dict(**seal,adjudication=sha(RUN/'tiebreak.csv'),decisions=decisions)
    if cmd=='lock':
        write(RUN/'locked.json',lock)
        print('Locked SHA-256',sha(RUN/'locked.json'))
        return
    require(read(RUN/'locked.json')==lock,'locked labels changed')
    results=analyze(ex,raw,dict(zip(keys,decisions)))
    write(RUN/'results.json',dict(locked_sha=sha(RUN/'locked.json'),commit=head,results=results))
    print('Scored results.json')

if __name__=='__main__':
    os.environ['HF_HUB_OFFLINE']='1'
    parser=argparse.ArgumentParser()
    parser.add_argument('cmd',choices=['check','generate','compare','lock','score'])
    cmd=parser.parse_args().cmd
    head=frozen()
    ex=inputs()
    if cmd=='check':
        import runner
        model,tok,u,w=preflight()
        with runner.edit_session(model,[23]):
            apply(model,u,w,8)
        require(runner.weights_fingerprint(model)==CFG['fingerprint'],'restore failed')
        print('Inputs, XPU, fingerprint, edit columns and restoration verified. No text generated.')
    elif cmd=='generate':
        generate(ex,head)
    else:
        review(cmd,ex,head)
