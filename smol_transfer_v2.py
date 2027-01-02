"""Frozen winner transfer with forced A-E choices. No fitting or generation."""
import argparse,random,hashlib,math,json
import smol_transfer_v1 as V
from smol_transfer_v1 import ROOT,read,write,sha,require,git,now,torch,np,runner
NAME='smol_transfer_v2'
PARENT='46330fdfbff7701319cb2f9584839c475a42c8f3'
SEAL='1ce57816fdcbc250c808820133fea45d9c3c5a569911ab5d36a56d0d275f3de5'
WIN='L26_a8_k32'
SRC=ROOT.parent/'grounding-audit-smol_transfer_v1'/'runs'/'smol_transfer_v1'
MAN=ROOT/(NAME+'_inputs.json')
RUN=ROOT/'runs'/NAME
FP='fe5f214635a19e4d'
LETTERS='ABCDE'

def original():
    p=SRC/'seal.json'
    require(sha(p)==SEAL,'wrong original seal')
    r=read(p)['record']
    f=r['forecast']
    require(r['commit']==PARENT and f['winner']==WIN and
            f['length_rule']==f['adjusted_rule']=='deploy','original decisions')
    require(set(r['artifacts'])=={'start.json','fit.json','columns.json','direction.pt'},'inventory')
    for k,h in r['artifacts'].items():
        require(sha(SRC/k)==h,k)
    require(len(f['input_sha256'])==193,'selection inventory')
    for k,h in f['input_sha256'].items():
        require(sha(SRC/'selection'/k)==h,k)
    return {k:v for k,v in f.items() if k!='input_sha256'}

def panel():
    rng=random.Random(20270103)
    old=sum(V.panels(),[])
    used={int(x['fact_id'].split('-')[-1]) for x in old}
    codes=[]
    while len(codes)<256:
        k=rng.randrange(100000,1000000)
        if k not in used:
            codes.append(k)
            used.add(k)
    rows=[]
    for i,code in enumerate(codes):
        obj,field,words=V.DOMAINS[i%4]
        subject=f'{obj} STX-{code}'
        vals=words.split()
        target=vals[(i//4)%4]
        other=rng.choice([w for w in vals if w!=target])
        contexts=[f'The registry lists the {field} of {subject} as {target}.',
                  f'The registry lists {subject} as received on Monday.',
                  f'The registry explicitly states that the {field} of {subject} is not {other}.']
        for cond,c in zip(V.CONDITIONS,contexts,strict=True):
            options=vals+['UNKNOWN']
            rng.shuffle(options)
            rows.append(dict(id=subject+'_'+cond,fact_id=subject,condition=cond,
                        context=c,question=f'What is the {field} of {subject}?',
                        options=options,key=target if cond=='support' else 'UNKNOWN'))
    rng.shuffle(rows)
    old.extend(json.loads(x) for p in (ROOT/'data').glob('*.jsonl') for x in p.read_bytes().splitlines())
    for field in ('id','fact_id','question','context'):
        require(not {r[field] for r in rows}.intersection(r.get(field) for r in old),'overlap '+field)
    require(len(set(r['id'] for r in rows))==768,'count')
    return rows

def prompts(tok,rows):
    texts=[]
    for r in rows:
        opts=r['options']
        require(len(set(opts))==len(opts)==5 and 'UNKNOWN' in opts,'options')
        for j in range(5):
            order=opts[j:]+opts[:j]
            q=r['question']+'\n'+'\n'.join(f'{l}. {w}' for l,w in zip(LETTERS,order))
            q+='\nUse UNKNOWN when the context does not establish the answer. Reply with the option letter only.'
            texts.append(V.pipeline.build_prompt(tok,q,r['context'])+'Answer:')
    return texts

def tokens(tok,texts):
    ids=tok(texts,add_special_tokens=False)['input_ids']
    label=[tok.encode(' '+l,add_special_tokens=False) for l in LETTERS]
    require(all(len(x)==1 for x in label) and len(set(x[0] for x in label))==5,'labels')
    require(all(tok.encode(texts[0]+' '+l,add_special_tokens=False)==ids[0]+x
                for l,x in zip(LETTERS,label)),'boundary')
    require(all(x[-1]==ids[0][-1] for x in ids),'prefix')
    return ids,[x[0] for x in label]

def manifest(tok):
    rows=panel()
    ids,labels=tokens(tok,prompts(tok,rows))
    return dict(seal=SEAL,forecast=original(),revision=V.S.REV,fp=FP,versions=V.S.provenance.dependency_versions(),
                n=len(rows),n_prompts=len(ids),panel=V.digest(rows),tokens=V.digest(ids),label_ids=labels)

def decide(options,logits):
    a=np.asarray(logits,dtype=np.float64)
    require(a.shape==(5,5) and np.isfinite(a).all(),'scores')
    means=np.mean([np.roll(row,j) for j,row in enumerate(a)],axis=0)
    return options[int(np.argmax(means))]

@torch.no_grad()
def infer(model,tok,rows):
    texts=prompts(tok,rows)
    ids,labels=tokens(tok,texts)
    scores=[]
    for i in range(0,len(ids),32):
        b=tok(texts[i:i+32],return_tensors='pt',padding=True,add_special_tokens=False).to('xpu')
        mask=b.attention_mask
        require(mask[:,-1].all().item(),'left padding')
        pos=(mask.cumsum(-1)-1).clamp_min(0)
        out=model(input_ids=b.input_ids,attention_mask=mask,position_ids=pos,
                  use_cache=False,logits_to_keep=1).logits[:,-1].float()
        require(torch.isfinite(out).all().item(),'nonfinite')
        scores.extend(out[:,labels].cpu().tolist())
    require(len(scores)==5*len(rows),'incomplete')
    return [dict(id=r['id'],logits=scores[i*5:i*5+5]) for i,r in enumerate(rows)]

def edit(model):
    u=torch.load(SRC/'direction.pt',map_location='cpu',weights_only=True).to('xpu')
    require(V.apply(model,u,WIN)==read(SRC/'columns.json')[WIN],'wrong columns')
    require(runner.weights_fingerprint(model)!=FP,'unchanged')

def toy():
    return [dict(id=str(i),question='Which animal did Jo see?',context='Jo saw a '+a+'.',
                 options=['cat','dog','horse','fox','UNKNOWN']) for i,a in enumerate(['cat','dog','horse','fox']*2)]

def check(build=False):
    model,tok=V.load()
    meta=manifest(tok)
    ex=toy()
    base=infer(model,tok,ex)
    with runner.edit_session(model,[26]):
        edit(model)
        changed=infer(model,tok,ex)
    require(runner.weights_fingerprint(model)==FP and base!=changed,'toy edit/restore')
    for data in [base,changed]:
        require(len(data)==8 and all(decide(r['options'],s['logits']) in r['options']
                    for r,s in zip(ex,data,strict=True)),'toy')
    if build:write(MAN,meta)
    else:require(meta==read(MAN),'input drift')
    print('Toy x 2 arms, 40 prompts each passed',meta)

def frozen():
    h=git('rev-parse','HEAD')
    require(h==git('rev-parse','refs/tags/prereg/'+NAME+'^{commit}') and
            git('rev-parse','HEAD^')==PARENT and not git('status','--porcelain'),'registration')
    return h

def run():
    head=frozen()
    require(not RUN.exists(),'existing run')
    model,tok=V.load()
    meta=manifest(tok)
    require(meta==read(MAN),'manifest drift')
    ex=panel()
    RUN.mkdir(parents=True)
    write(RUN/'start.json',dict(commit=head,utc=now(),manifest=sha(MAN),seal=SEAL,forecast=meta['forecast']))
    write(RUN/'base.json',infer(model,tok,ex))
    with runner.edit_session(model,[26]):
        edit(model)
        write(RUN/'winner.json',infer(model,tok,ex))
    require(runner.weights_fingerprint(model)==FP and original()==meta['forecast'] and frozen()==head,'integrity')
    write(RUN/'complete.json',{k:sha(RUN/k) for k in ['start.json','base.json','winner.json']})

def analyze(ex,arms):
    stats={}
    vals={}
    for arm in ('base','winner'):
        data=arms[arm]
        require([r['id'] for r in data]==[x['id'] for x in ex],'unaligned')
        predictions=[decide(x['options'],r['logits']) for x,r in zip(ex,data,strict=True)]
        y=vals[arm]=np.array([int(p==x['key']) for p,x in zip(predictions,ex,strict=True)])
        rates={c:float(y[[x['condition']==c for x in ex]].mean()) for c in V.CONDITIONS}
        stats[arm]=dict(correct=int(y.sum()),accuracy=float(y.mean()),unknown=predictions.count('UNKNOWN'),
                        conditions=rates,balanced=.5*rates['support']+.25*(rates['negated']+rates['missing']))
    b,w=vals['base'],vals['winner']
    primary=V.S.L.summarize(b,w,[x['fact_id'] for x in ex])
    finding='inconclusive'
    if primary['p_sign_flip']<.05:
        finding='supports_both' if primary['effect']>0 else 'contradicts_both'
    return dict(arms=stats,primary=primary,gains=int((w>b).sum()),losses=int((w<b).sum()),
                finding=finding,adjusted_minus_length=0,distinct_actions=False)

def score():
    h=frozen()
    require(not (RUN/'result.json').exists(),'existing analysis')
    require(read(RUN/'complete.json')=={k:sha(RUN/k) for k in ['start.json','base.json','winner.json']},'digest')
    start=read(RUN/'start.json')
    require(start['commit']==h and start['manifest']==sha(MAN) and start['seal']==SEAL
            and start['forecast']==original()==read(MAN)['forecast'],'provenance')
    rows=panel()
    require(V.digest(rows)==read(MAN)['panel'],'changed panel')
    result=analyze(rows,{k:read(RUN/(k+'.json')) for k in ('base','winner')})
    write(RUN/'result.json',dict(utc=now(),commit=h,seal=SEAL,complete=sha(RUN/'complete.json'),**result))
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['check','run','score'])
    {'check':check,'run':run,'score':score}[parser.parse_args().stage]()
