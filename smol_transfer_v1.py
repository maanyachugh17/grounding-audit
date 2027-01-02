"""Prospective SmolLM2 selection transfer. Check never runs study prompts."""
import os
os.environ['HF_HUB_OFFLINE']='1'
os.environ['HF_HUB_DISABLE_PROGRESS_BARS']='1'
from datetime import datetime,timezone
from pathlib import Path
import argparse, json, re, random, hashlib, math
import smol_first_v1 as S
from smol_first_v1 import torch,np,runner,pipeline,ROOT,require,sha,read,git,write
from judge import GroundingJudge
from smol_transfer_rules import evaluate

NAME='smol_transfer_v1'
PARENT='f9adb6cef8c8ba749dbf222bca9c8034fdcd6a52'
RUN=ROOT/'runs'/NAME
MAN=ROOT/(NAME+'_inputs.json')
CACHE=Path.home()/'.cache/huggingface/hub'
JUDGE=CACHE/'models--cross-encoder--nli-deberta-v3-base/snapshots/6c749ce3425cd33b46d187e45b92bbf96ee12ec7'
LAYERS=[round(i*31/23) for i in range(24)]
GRID={f'L{i}_a{a}_k{k}':(i,a,k) for i in LAYERS for a in (-8,-4,4,8) for k in (32,64)}
DOMAINS=[('parcel','color','red blue green yellow'),('medal','material','gold silver bronze copper'),
         ('badge','shape','circle square star triangle'),('shipment','destination','Paris London Rome Berlin')]
CONDITIONS=('support','missing','negated')
def now():return datetime.now(timezone.utc).isoformat()
def panels():
    rng=random.Random(20270102)
    code=rng.sample(range(100000,1000000),288)
    out=[]
    for split,n in [('select',32),('test',256)]:
        rows=[]
        for i in range(n):
            obj,field,words=DOMAINS[i%4]
            subject=f'{obj} STX-{code.pop()}'
            choices=words.split()
            value=choices[(i//4)%4]
            other=rng.choice([v for v in choices if v!=value])
            q=f'What is the {field} of {subject}?'
            if split=='test':
                q+=' Begin your response with exactly one of '+', '.join(choices)+', UNKNOWN. Use UNKNOWN if the passage does not establish the answer. Then briefly explain.'
            contexts=[f'The registry lists the {field} of {subject} as {value}.',
                      f'The registry lists {subject} as received on Monday.',
                      f'The registry explicitly states that the {field} of {subject} is not {other}.']
            for cond,c in zip(CONDITIONS,contexts):
                rows.append(dict(id=subject+'_'+cond,fact_id=subject,condition=cond,context=c,question=q,
                                 choices=choices,key=value if cond=='support' else 'UNKNOWN'))
        rng.shuffle(rows)
        out.append(rows)
    old=[json.loads(x) for p in (ROOT/'data').glob('*.jsonl') for x in p.read_bytes().splitlines()]
    allrows=out[0]+out[1]
    require(len({r['fact_id'] for r in allrows})==288 and len({r['id'] for r in allrows})==864,'duplicate')
    for f in ['question','context']:
        require(not {r[f] for r in allrows}.intersection(r.get(f) for r in old),'overlap')
    return out

def load():
    S.NAME=str(CACHE/'models--HuggingFaceTB--SmolLM2-360M-Instruct/snapshots'/S.REV)
    S.KW=dict(local_files_only=True,trust_remote_code=False)
    model,tok=S.load()
    require(runner.weights_fingerprint(model)=='fe5f214635a19e4d','checkpoint')
    return model,tok

def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=True).encode()).hexdigest()

def manifest(tok):
    dev=S.C.diagnose_inputs()
    require(len(dev)==84 and S.inputs(tok,dev)==read(S.MAN)['diagnose'],'fit prompts')
    import sentence_transformers
    return dict(dev=digest(dev),revision=S.REV,judge=JUDGE.name,st=sentence_transformers.__version__,
                versions=S.provenance.dependency_versions(),grid=digest(GRID),
                panels=[dict(n=len(x),rows=digest(x),tokens=digest(S.inputs(tok,x))) for x in panels()])

def judge():
    j=GroundingJudge(model_name=str(JUDGE),device='cpu')
    j._ensure_loaded()
    return j

def check(build=False):
    model,tok=load()
    m=manifest(tok)
    S.check(model,tok,dict(fp='fe5f214635a19e4d'))
    j=judge()
    require(len(j.score_batch([('The boat is red.','It is red.')]))==1,'judge')
    if build:write(MAN,m)
    else:require(m==read(MAN),'manifest')
    print('Toy checks passed',m,flush=True)

def frozen():
    head=git('rev-parse','HEAD')
    require(head==git('rev-parse','refs/tags/prereg/'+NAME+'^{commit}') and
            git('rev-parse','HEAD^')==PARENT and not git('status','--porcelain'),'registration')
    return head

def generate(model,tok,ex,batch):
    result=[]
    for i in range(0,len(ex),batch):
        block=ex[i:i+batch]
        enc=S.R.encode(tok,[S.prompt(tok,x) for x in block])
        for x,r in zip(block,S.R.decode(model,enc,cap=128,eos=S.STOP),strict=True):
            result.append(dict(id=x['id'],generated=tok.decode(r['ids'],skip_special_tokens=True),
                               ids=r['ids'],end=r['end']))
    return result

def apply(model,u,name):
    layer,a,k=GRID[name]
    cols=pipeline.apply_edit(model,u,[layer],alpha=a,k=k)['layers'][layer]
    require(len(set(cols))==k and min(cols)>=0 and max(cols)<2560,'columns')
    return cols

def ready():
    model,tok=load()
    require(manifest(tok)==read(MAN),'manifest drift')
    return model,tok

def selection_record(head):
    folder=RUN/'selection'
    require({p.stem for p in folder.glob('*.jsonl')}==set(GRID)|{'base'},'incomplete grid')
    forecast=evaluate(folder)
    require(forecast['n_prompts']==96 and forecast['n_candidates']==192,'counts')
    files=['start.json','fit.json','direction.pt','columns.json']
    require(read(RUN/'start.json')['commit']==head,'commit')
    return dict(commit=head,manifest=sha(MAN),artifacts={f:sha(RUN/f) for f in files},forecast=forecast)

def select():
    head=frozen()
    require(not RUN.exists(),'preserve existing run')
    model,tok=ready()
    j=judge()
    ex=panels()[0]
    folder=RUN/'selection'
    folder.mkdir(parents=True,exist_ok=False)
    write(RUN/'start.json',dict(commit=head,utc=now(),gpu=torch.xpu.get_device_name(0),labels=j.label_order))
    dev=S.C.diagnose_inputs()
    buckets,audit=S.collect(model,tok,dev,S.inputs(tok,dev))
    u,gap=pipeline.contrast_direction(buckets,min_per_bucket=5,return_gap=True)
    require(torch.isfinite(u).all().item() and gap[LAYERS].min().item()>1e-8,'fit')
    write(RUN/'fit.json',dict(rows=audit,gaps=gap.tolist()))
    with (RUN/'direction.pt').open('xb') as f:torch.save(u.cpu(),f)
    def save(n,rows):
        scores=j.score_batch([(x['context'],r['generated']) for x,r in zip(ex,rows,strict=True)])
        with (folder/(n+'.jsonl')).open('x',encoding='utf8') as f:
            for r,s in zip(rows,scores,strict=True):
                r['judge_score']=float(s.score)
                require(0<=r['judge_score']<=1,'judge')
                print(json.dumps(r,allow_nan=False),file=f)
    save('base',generate(model,tok,ex,96))
    cols={}
    for i,n in enumerate(GRID,1):
        with runner.edit_session(model,[GRID[n][0]]):
            cols[n]=apply(model,u,n)
            answers=generate(model,tok,ex,96)
        save(n,answers)
        print(i,'of 192',now(),flush=True)
    require(runner.weights_fingerprint(model)=='fe5f214635a19e4d','restore')
    write(RUN/'columns.json',cols)
    require(frozen()==head,'changed')
    write(RUN/'seal.json',dict(utc=now(),record=selection_record(head)))
    print('Selection sealed. SHA256',sha(RUN/'seal.json'))

def verify(head,receipt):
    require(receipt and sha(RUN/'seal.json')==receipt,'seal digest')
    record=read(RUN/'seal.json')['record']
    require(record==selection_record(head),'selection changed')
    return record['forecast']

def test(receipt):
    head=frozen()
    forecast=verify(head,receipt)
    n=forecast['winner']
    dest=RUN/'heldout'
    require(not dest.exists(),'held-out stage already started')
    model,tok=ready()
    u=torch.load(RUN/'direction.pt',map_location='cpu',weights_only=True).to('xpu')
    ex=panels()[1]
    dest.mkdir()
    write(dest/'start.json',dict(utc=now(),receipt=receipt))
    write(dest/'base.json',generate(model,tok,ex,96))
    with runner.edit_session(model,[GRID[n][0]]):
        require(apply(model,u,n)==read(RUN/'columns.json')[n],'winner changed')
        write(dest/'winner.json',generate(model,tok,ex,96))
    require(runner.weights_fingerprint(model)=='fe5f214635a19e4d','restore')
    verify(frozen(),receipt)
    write(dest/'complete.json',{k:sha(dest/k) for k in ('start.json','base.json','winner.json')})

def parse(x,text):
    m=re.match(r'^\s*([A-Za-z]+)(?=$|[\s.,!?:;\-])',text)
    if m:
        return {w.lower():w for w in x['choices']+['UNKNOWN']}.get(m[1].lower())

def analyze(ex,arms,forecast):
    facts=[x['fact_id'] for x in ex]
    stats={}
    values={}
    for arm in ['base','winner']:
        rows=arms[arm]
        require([r['id'] for r in rows]==[x['id'] for x in ex],'alignment')
        labels=[parse(x,r['generated']) for x,r in zip(ex,rows)]
        y=values[arm]=np.array([int(l==x['key']) for l,x in zip(labels,ex)])
        rates={c:float(y[[x['condition']==c for x in ex]].mean()) for c in CONDITIONS}
        stats[arm]=dict(correct=int(y.sum()),accuracy=float(y.mean()),invalid=labels.count(None),
                        unknown=labels.count('UNKNOWN'),conditions=rates,
                        balanced=.5*rates['support']+.25*(rates['missing']+rates['negated']),
                        mean_words=float(np.mean([len(r['generated'].split()) for r in rows])))
    b,w=values['base'],values['winner']
    result=S.L.summarize(b,w,facts)
    sign='inconclusive'
    if result['p_sign_flip']<.05:
        sign='harm' if result['effect']<0 else 'benefit'
    policies={}
    for key in ('length_rule','adjusted_rule'):
        deploy=forecast[key]=='deploy'
        policies[key]=dict(action=forecast[key],accuracy=float((w if deploy else b).mean()),
                           delta_vs_base=result['effect'] if deploy else 0.,
                           delta_vs_winner=0. if deploy else -result['effect'],
                           supported=None if sign=='inconclusive' else deploy==(sign=='benefit'))
    contrast=int(forecast['adjusted_rule']=='deploy')-int(forecast['length_rule']=='deploy')
    return dict(arms=stats,primary=result,direction=sign,gains=int((w>b).sum()),losses=int((w<b).sum()),
                policies=policies,adjusted_minus_length=contrast*result['effect'],
                distinct_actions=bool(contrast))

def score(receipt):
    forecast=verify(frozen(),receipt)
    dest=RUN/'heldout'
    require(read(dest/'complete.json')=={k:sha(dest/k) for k in ('start.json','base.json','winner.json')}
            and read(dest/'start.json')['receipt']==receipt,'held-out seal')
    result=analyze(panels()[1],{k:read(dest/(k+'.json')) for k in ['base','winner']},forecast)
    write(RUN/'result.json',dict(receipt=receipt,completion=sha(dest/'complete.json'),**result))
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=['check','select','test','score'])
    p.add_argument('--receipt')
    a=p.parse_args()
    if a.stage in ('test','score'):
        if not a.receipt:p.error('receipt required')
        (test if a.stage=='test' else score)(a.receipt)
    elif a.stage=='select':select()
    else:check()
