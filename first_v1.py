"""Fresh fact 2x2 evaluation; check uses toy model inputs only."""
import argparse,json,secrets
from datetime import datetime,timezone
import controls_v1 as K
from controls_v1 import C,R,L,runner,torch,np,gstats
from length_v1 import ROOT,require,git,read,write,sha
import first_data
RUN=ROOT/'runs/first_v1'
PARENT='4c9441732228ffb17b3ab27312c739f4b2b06913'
MODELS=('qwen25','qwen35')
ARMS=('base_full','base_first','edit_full','edit_first')
def frozen():
    h=git('rev-parse','HEAD')
    require(h==git('rev-parse','refs/tags/prereg/first_v1^{commit}') and git('rev-parse','HEAD^')==PARENT
            and not git('status','--porcelain'),'registration')
    return h

def panel():
    ex=list(map(json.loads,(ROOT/'data/first_v1.jsonl').read_bytes().splitlines()))
    require(ex==first_data.build() and len(ex)==432 and len({e['question'] for e in ex})==144,'panel')
    old=L.inputs()
    for n in ('examples','confirm_v1'):
        old+=list(map(json.loads,(ROOT/f'data/{n}.jsonl').read_bytes().splitlines()))
    for f in ['question','context']:
        require(not {e[f] for e in ex}&{e[f] for e in old},'overlap')
    return ex

def views(tok,ids):
    n=K.cuts(tok,ids)[0]
    return {k:dict(tokens=len(t),text=tok.decode(t,skip_special_tokens=True)) for k,t in [('full',ids),('first',ids[:n])]}

def generate(v,check):
    ex=panel()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    if v==MODELS[0]:
        model,tok,u,w=L.preflight()
        model.set_attn_implementation('eager')
        fp,eos=L.CFG['fingerprint'],R.EOS
        def apply(alpha):L.apply(model,u,w,alpha)
    else:
        model,tok,_=C.load()
        r=ROOT.parent/'grounding-audit-cross_v1/runs/cross_v1'
        for n in ['selection.json','direction.pt']:
            require(sha(r/n)==read(ROOT/'trajectory_v1_sources.json')['cross_v1'][n],n)
        u=torch.load(r/'direction.pt',map_location='xpu',weights_only=True)
        fp,eos=C.FP,C.STOP
        def apply(alpha):require(C.intervene(model,u,alpha)==read(r/'selection.json')['columns'],'columns')
    def batch(items):
        return R.encode(tok,[R.build_prompt(tok,x['question'],x['context']) for x in items])
    toy=batch([dict(question='What color is the flag?',context='The flag is green.'),
               dict(question='What color is the small box?',context='The box is not red.')])
    ref=R.decode(model,toy,cap=8,eos=eos)
    with runner.edit_session(model,[23]):
        apply(0)
        require(runner.weights_fingerprint(model)==fp and ref==R.decode(model,toy,cap=8,eos=eos),'zero')
    rows=[{} for e in ex]
    def collect(arm):
        for j in range(0,len(ex),8):
            outputs=R.decode(model,batch(ex[j:j+8]),cap=128,eos=eos)
            for i,a in enumerate(outputs,j):
                rows[i][arm+'_raw']=a
                for view,x in views(tok,a['ids']).items():rows[i][arm+'_'+view]=x
            print(v,arm,j//8+1,'/54',flush=True)
    if not check:collect('base')
    with runner.edit_session(model,[23]):
        apply(8)
        require(runner.weights_fingerprint(model)!=fp,'edit')
        if check:
            for a in R.decode(model,toy,cap=8,eos=eos):views(tok,a['ids'])
        else:collect('edit')
    require(runner.weights_fingerprint(model)==fp,'restore')
    if check:
        print(v,'passed toy XPU check',flush=True)
        return
    require(all(all(k in x for k in ARMS) for x in rows),'missing')
    return rows

import csv
FIELDS=['n','question','context','answer','core','ok']

def sheet(p,keys,ex,ix):
    with p.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(FIELDS)
        for j in ix:
            i,text=keys[j]
            w.writerow([j,ex[i]['question'],ex[i]['context'],text,'',''])

def ratings(p,keys,ex,ix):
    out={}
    with p.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f)
        require(next(reader)==FIELDS,'fields')
        for n,q,c,a,core,ok in reader:
            j=int(n)
            require(j in ix and j not in out,'id')
            i,text=keys[j]
            require([q,c,a]==[ex[i]['question'],ex[i]['context'],text],'changed')
            require(core+ok in ('00','10','11') and len(core)==1,'binary or inconsistent')
            out[j]=[int(core),int(ok)]
    require(set(out)==set(ix),'missing')
    return out

def analyze(ex,data,lab):
    facts=[e['fact_id'] for e in ex]
    groups=sorted({e['condition'] for e in ex})
    out={}
    tests=[]
    for v in MODELS:
        rows=data[v]
        report={}
        for j,label in enumerate(['core','ok']):
            scores={k:np.array([lab[i,row[k]['text']][j] for i,row in enumerate(rows)],float) for k in ARMS}
            arms={}
            for k,a in scores.items():
                n=np.array([row[k]['tokens'] for row in rows])
                arms[k]=dict(correct=int(a.sum()),accuracy=float(a.mean()),tokens=float(n.mean()),empty=int(sum(n==0)),
                             by_condition={g:float(a[[e['condition']==g for e in ex]].mean()) for g in groups})
            b,f,e,t=[scores[k] for k in ARMS]
            effects={}
            for name,x,y in [('first_edit',f,t),('full_edit',b,e),('base_cut',b,f),('edit_cut',e,t),
                             ('interaction',e-b,t-f)]:
                d=L.summarize(x,y,facts)
                d['left_mean']=d.pop('base')
                d['right_mean']=d.pop('winner')
                if name!='interaction':d.update(gains=int(sum(y>x)),losses=int(sum(y<x)))
                if label=='ok' and name in ('first_edit','base_cut','interaction'):tests.append(d)
                effects[name]=d
            report[label]=dict(arms=arms,effects=effects)
        report['additional_failure_counts']={k:report['core']['arms'][k]['correct']-report['ok']['arms'][k]['correct'] for k in ARMS}
        out[v]=report
    require(len(tests)==6,'family')
    for d,p in zip(tests,gstats.holm([d['p_sign_flip'] for d in tests])):
        d.update(holm=p,decision=('positive' if d['effect']>0 else 'negative') if p<=.05 and d['effect'] else 'inconclusive')
    return dict(models=out,replicated_positive={k:all(out[v]['ok']['effects'][k]['decision']=='positive' for v in MODELS)
                for k in ['first_edit','base_cut','interaction']})

def review(cmd,ex,head,data):
    unique=sorted({(i,row[k]['text']) for rows in data.values() for i,row in enumerate(rows) for k in ARMS})
    path=RUN/'keys.json'
    form=RUN/'review.csv'
    meta=RUN/'export.json'
    stages={v:sha(RUN/(v+'.seal.json')) for v in MODELS}
    if cmd=='export':
        secrets.SystemRandom().shuffle(unique)
        write(path,unique)
        sheet(form,unique,ex,range(len(unique)))
        write(meta,dict(commit=head,keys=sha(path),review=sha(form),stages=stages))
        print('Blinded answers',len(unique))
        return
    require(read(meta)==dict(commit=head,keys=sha(path),review=sha(form),stages=stages),'changed export')
    keys=list(map(tuple,read(path)))
    require(sorted(keys)==unique,'mapping')
    ix=set(range(len(keys)))
    files=[RUN/'review_a.csv',RUN/'review_b.csv']
    a,b=[ratings(p,keys,ex,ix) for p in files]
    diff=sorted(i for i in ix if a[i]!=b[i])
    tie=RUN/'tiebreak.csv'
    seal=dict(commit=head,export=sha(meta),reviews=list(map(sha,files)))
    if cmd=='compare':
        write(RUN/'reviews.json',seal)
        sheet(tie,keys,ex,diff)
        return
    require(read(RUN/'reviews.json')==seal,'changed reviews')
    t=ratings(tie,keys,ex,set(diff))
    for i in diff:
        require(all(t[i][j] in (a[i][j],b[i][j]) for j in (0,1)),'changed agreed field')
    decisions=[t.get(i,a[i]) for i in range(len(keys))]
    lock=dict(**seal,tie=sha(tie),decisions=decisions)
    if cmd=='lock':
        write(RUN/'locked.json',lock)
        print('Locked',sha(RUN/'locked.json'))
        return
    require(cmd=='score' and read(RUN/'locked.json')==lock,'lock')
    results=analyze(ex,data,dict(zip(keys,decisions)))
    write(RUN/'results.json',dict(commit=head,lock=sha(RUN/'locked.json'),results=results))

def main(cmd):
    if cmd=='check':
        for v in MODELS:generate(v,True)
        return
    head=frozen()
    ex=panel()
    if cmd=='first':
        RUN.mkdir()
        write(RUN/'start.json',dict(commit=head,utc=datetime.now(timezone.utc).isoformat()))
    require(read(RUN/'start.json')['commit']==head,'start')
    data={}
    for v,stage in zip(MODELS,['first','second']):
        path=RUN/(v+'.json')
        seal=RUN/(v+'.seal.json')
        if cmd==stage:
            require(not path.exists() and not seal.exists(),'exists')
            rows=generate(v,False)
            require(head==frozen(),'changed checkout')
            write(path,rows)
            write(seal,dict(commit=head,raw=sha(path)))
            return
        require(read(seal)==dict(commit=head,raw=sha(path)),'stage')
        data[v]=read(path)
        require(len(data[v])==len(ex),'size')
    review(cmd,ex,head,data)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('cmd',choices=['check','first','second','export','compare','lock','score'])
    main(ap.parse_args().cmd)
