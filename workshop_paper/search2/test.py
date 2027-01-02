"""PLAN.md, step 3. The unedited model and the frozen picks on facts that played no part in the search. Same decoder and batch size as the search."""
from common import *
which=sys.argv[1]; f={'A':'confirm_v1','B':'length_v1'}[which]; out=H+f'test_{which}_answers.json'; assert not os.path.exists(out),'already run'
pk=json.load(open(H+'picks.json')); assert pk['answers']==sha(H+'search_answers.jsonl'); P={k:v['edit'] for k,v in pk['picks'].items()}; use=sorted(set(P.values())) if which=='A' else [P['judge']]
ex=rows(f); m,tok=load(); E=encs(tok,ex,48); u=torch.load(W+'/study6_rerun/'+DIRECTION).to('mps'); N={n[0]:n[1:] for n in NAMES}; t0=time.time(); o=dict(picks=P,arms={'base':answer(m,tok,E)}); print('unedited',round(time.time()-t0),'s',flush=True)
for n in use: o['arms'][n],_=edited(m,tok,E,u,*N[n]); print(n,round(time.time()-t0),'s',flush=True)
assert runner.weights_fingerprint(m)==X.FP; json.dump(o,open(out,'x')); print('sealed',sha(out)[:16])
