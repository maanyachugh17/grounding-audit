"""Recreate the 97 earlier facts on one device and compare with the stored answers."""
from common import *
dev=sys.argv[1]; t0=time.time(); ex=load_jsonl(G+'/data/examples.jsonl'); m,t=load(dev); out={}
def go(name):
    for split in ('test','holdout'):
        e=[x for x in ex if x.split==split]; old=[json.loads(l) for l in open(f'{G}/runs/arc_v2/gens/{split}/{name}.jsonl')]; assert [o['id'] for o in old]==[x.id for x in e]
        new=runner.generate_batch(m,t,[pipeline.build_prompt(t,x.question,x.context) for x in e],128,dev,96); out[name,split]=[(x.id,a,o['generated']) for x,a,o in zip(e,new,old)]
go('base')
with runner.edit_session(m,[23]): edit(m,8,'arc_v2'); go('winner')
assert runner.weights_fingerprint(m)==FP
json.dump({f'{a}_{b}':v for (a,b),v in out.items()},open(f'{S}/calib_{dev}.json','w'))
for k,v in out.items(): print(dev,k,'identical',sum(a==b for _,a,b in v),'of',len(v))
print(dev,'total',sum(a==b for v in out.values() for _,a,b in v),'of',sum(map(len,out.values())),'seconds',round(time.time()-t0))
