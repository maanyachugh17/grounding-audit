"""Study 2 once: unedited, strength zero, edited. length_v1.draw with the device changed and nothing else."""
from common import *
import hashlib,numpy as np,length_v1 as L
assert not os.path.exists('answers.json'),'already run'; ex=L.inputs(); dev='mps'; t0=time.time(); m,t=load(dev)
eos=m.generation_config.eos_token_id; eos=set(eos if isinstance(eos,list) else [eos]); dec=lambda i:t.decode(i,skip_special_tokens=True)
def draw():
    rows=[]
    for split in ('test','holdout'):
        ps=[pipeline.build_prompt(t,e['question'],e['context']) for e in ex if e['split']==split]
        for s in range(0,len(ps),L.CFG['batch_size']):
            enc=t(ps[s:s+L.CFG['batch_size']],return_tensors='pt',padding=True).to(dev)
            with torch.no_grad(): g=m.generate(**enc,max_new_tokens=L.CFG['long'],do_sample=False,pad_token_id=t.pad_token_id)
            rows+=[L.representations(i,eos,dec) for i in g[:,enc['input_ids'].shape[1]:].tolist()]
    assert len(rows)==len(ex); return rows
raw={'base':draw()}
with runner.edit_session(m,[23]): edit(m,0,'confirm_v1'); print('strength zero identical to unedited:',raw['base']==draw())
with runner.edit_session(m,[23]): edit(m,8,'confirm_v1'); raw['winner']=draw()
assert runner.weights_fingerprint(m)==FP; json.dump(raw,open('answers.json','x'),indent=1); print('answers sealed',hashlib.sha256(open('answers.json','rb').read()).hexdigest()[:16],'seconds',round(time.time()-t0))
V=L.make_views(raw); pub=json.load(open(G+'/reports/length_v1_results.json'))['results']; c=[('prompts',len(V),432),('review rows',len(L.items(V)),1172)]
for x in L.METHODS:
    c+=[(f'{x} over 24',sum(r['cut_short'] for r in raw[x]),pub['truncation'][x]['over_24']),(f'{x} reached 128',sum(r['hit_long'] for r in raw[x]),pub['truncation'][x]['reached_128']),(f'{x} shortened',sum(v[x]['matched']!=v[x]['short'] for v in V),pub['truncation'][x]['shortened_for_matching'])]
    c+=[(f'{x} mean words {s}',float(np.mean([len(v[x][s].split()) for v in V])),pub[s]['mean_words'][x]) for s in L.VIEWS]
ok=[abs(a-b)<1e-9 for _,a,b in c]; [print('  ','match' if o else 'DIFFERS',*z) for o,z in zip(ok,c)]; print('published numbers matched:',sum(ok),'of',len(ok)); json.dump([dict(name=n,rerun=a,published=b) for n,a,b in c],open('fidelity.json','w'),indent=1)
