"""Free-response transfer. Check only tokenizes study prompts and verifies v1 assets."""
from smol_v3_dev import T,V,ROOT,DEV,runner,read,write,require,examples,development,earlier,codes,occupied
from smol_v3_scorer import classify,PASS
from smol_v3_validate import validate
from smol_transfer_v2 import sha,git,now,np
import argparse,collections,json
NAME='smol_transfer_v3'
PARENT='2b30b39373b8213a6321513e2fac0ec04abec73d'
MAN=ROOT/(NAME+'_inputs.json')
RUN=ROOT/'runs'/NAME
ARMS=('base','winner')

def panel():
    old=earlier()+sum(development(),[])
    ex=examples(codes(4621,256,occupied(old)),4622)
    old.extend(json.loads(x) for p in (ROOT/'data').glob('*.jsonl') for x in p.read_bytes().splitlines())
    for k in ('id','question','context','fact_id'):
        require(not {r[k] for r in ex}.intersection(x.get(k) for x in old),'overlap '+k)
    require(len({r['id'] for r in ex})==768 and len({r['fact_id'] for r in ex})==256,'inventory')
    return ex

def manifest(tok,validation):
    ex=panel()
    ids=V.S.inputs(tok,ex)
    return dict(parent=PARENT,seal=T.SEAL,forecast=T.original(),fp=T.FP,revision=V.S.REV,
                versions=V.S.provenance.dependency_versions(),validation=validation,
                n=len(ex),panel=V.digest(ex),tokens=V.digest(ids),
                scorer=sha_lf(ROOT/'smol_v3_scorer.py'))

def sha_lf(p):
    return V.hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()

def check(build=False):
    audit=validate()
    m,t=V.load()
    meta=manifest(t,audit)
    with runner.edit_session(m,[26]):T.edit(m)
    require(runner.weights_fingerprint(m)==T.FP,'restore')
    if build:write(MAN,meta)
    else:require(meta==read(MAN),'manifest drift')
    print(meta)

def frozen():
    h=git('rev-parse','HEAD')
    require(h==git('rev-parse','refs/tags/prereg/'+NAME+'^{commit}') and git('rev-parse','HEAD^')==PARENT
            and not git('status','--porcelain'),'registration')
    return h

def integrity():
    meta=read(MAN)
    require(T.original()==meta['forecast'] and T.SEAL==meta['seal'] and V.digest(panel())==meta['panel']
            and sha_lf(ROOT/'smol_v3_scorer.py')==meta['scorer'],'drift')
    return meta

def run():
    h=frozen()
    require(not RUN.exists(),'preserve existing run')
    meta=integrity()
    m,t=V.load()
    require(manifest(t,validate())==meta,'manifest')
    ex=panel()
    RUN.mkdir(parents=True)
    write(RUN/'start.json',dict(utc=now(),commit=h,manifest=sha(MAN),seal=T.SEAL,forecast=meta['forecast']))
    write(RUN/'base.json',V.generate(m,t,ex,96))
    with runner.edit_session(m,[26]):
        T.edit(m)
        write(RUN/'winner.json',V.generate(m,t,ex,96))
    require(runner.weights_fingerprint(m)==T.FP and integrity()==meta and frozen()==h,'end checks')
    write(RUN/'complete.json',{k:sha(RUN/k) for k in ('start.json','base.json','winner.json')})

def analyze(ex,arms):
    stats={};ys={}; uncertain={};details={}
    for arm in ARMS:
        data=arms[arm]
        require([r['id'] for r in data]==[x['id'] for x in ex],'unaligned rows')
        require(all((r['end'] in V.S.STOP and len(r['ids'])<128) or
                    (r['end'] is None and len(r['ids'])==128) for r in data),'token integrity')
        codes_=[classify(x,r['generated']) for x,r in zip(ex,data,strict=True)]
        y=ys[arm]=np.array([int(c in PASS) for c in codes_])
        uncertain[arm]=np.array([int(c in ('other','other_declaration')) for c in codes_])
        rates={c:float(y[[x['condition']==c for x in ex]].mean()) for c in V.CONDITIONS}
        details[arm]=[dict(id=r['id'],code=c) for r,c in zip(data,codes_,strict=True)]
        stats[arm]=dict(correct=int(y.sum()),accuracy=float(y.mean()),conditions=rates,
                      balanced=.5*rates['support']+.25*(rates['missing']+rates['negated']),
                      counts=dict(collections.Counter(codes_)),cap=sum(r['end'] is None for r in data),
                      words=float(np.mean([len(r['generated'].split()) for r in data])))
    b,w=ys['base'],ys['winner']
    primary=V.S.L.summarize(b,w,[x['fact_id'] for x in ex])
    finding='inconclusive'
    if primary['p_sign_flip']<.05:
        finding='supports_both' if primary['effect']>0 else 'contradicts_both'
    lo=float((w-b-uncertain['base']).mean())
    hi=float((w-b+uncertain['winner']).mean())
    return dict(arms=stats,primary=primary,gains=int((w>b).sum()),losses=int((w<b).sum()),
                finding=finding,adjusted_minus_length=0,distinct_actions=False,
                residual_reclassification_range=[lo,hi]),details

def score():
    h=frozen()
    require(not (RUN/'result.json').exists() and not (RUN/'codes.json').exists(),'existing analysis')
    meta=integrity()
    require(read(RUN/'complete.json')=={k:sha(RUN/k) for k in ('start.json','base.json','winner.json')},'digest')
    start=read(RUN/'start.json')
    require(start['commit']==h and start['manifest']==sha(MAN) and start['seal']==T.SEAL
            and start['forecast']==meta['forecast'],'provenance')
    result,details=analyze(panel(),{k:read(RUN/(k+'.json')) for k in ARMS})
    write(RUN/'codes.json',details)
    write(RUN/'result.json',dict(utc=now(),commit=h,seal=T.SEAL,complete=sha(RUN/'complete.json'),
                                  codes=sha(RUN/'codes.json'),**result))
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=['check','run','score'])
    {'check':check,'run':run,'score':score}[p.parse_args().stage]()
