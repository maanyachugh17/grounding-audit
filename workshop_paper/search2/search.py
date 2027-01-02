"""PLAN.md, step 1. Answers to the 96 selection prompts from the unedited model and all 192 edits. Can resume after an interruption."""
from common import *
BS=int(sys.argv[1]); out=H+'search_answers.jsonl'; ex=[e for e in rows('examples') if e['split']=='sweep']; assert len(ex)==96 and len({e['fact_id'] for e in ex})==32
done={json.loads(l)['edit'] for l in open(out)} if os.path.exists(out) else set(); t0=time.time(); m,tok=load(); E=encs(tok,ex,BS); u=torch.load(W+'/study6_rerun/'+DIRECTION).to('mps')
def put(n,a,cols=None):
    with open(out,'a') as f: f.write(json.dumps(dict(edit=n,columns=cols,answers=a))+'\n')
if 'base' not in done: put('base',answer(m,tok,E)); print('unedited',round(time.time()-t0),'s',flush=True)
for i,(n,l,a,k) in enumerate(NAMES):
    if n in done: continue
    put(n,*edited(m,tok,E,u,l,a,k))
    if i%8==7: assert runner.weights_fingerprint(m)==X.FP; print(i+1,'of 192',round(time.time()-t0),'s',flush=True)
put_=[json.loads(l) for l in open(out)]; assert [z['edit'] for z in put_]==['base']+[n[0] for n in NAMES] and all(len(z['answers'])==96 for z in put_)
assert runner.weights_fingerprint(m)==X.FP; print('search answers sealed',sha(out)[:16],round(time.time()-t0),'s')
