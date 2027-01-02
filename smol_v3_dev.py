"""Separate scorer development and validation samples only."""
import smol_transfer_v2 as T
import random
from smol_transfer_v2 import V,ROOT,write,read,require,runner
DEV=ROOT/'runs/smol_transfer_v3_dev'

def examples(codes,seed):
    rng=random.Random(seed)
    ex=[]
    for i,k in enumerate(codes):
        obj,field,values=V.DOMAINS[i%4]
        name=f'{obj} STX-{k}'
        target=values.split()[(i//4)%4]
        distractor=rng.choice([v for v in values.split() if v!=target])
        question=f'What is the {field} of {name}?'
        for cond,ctx in zip(V.CONDITIONS,[
              f'The registry lists the {field} of {name} as {target}.',
              f'The registry lists {name} as received on Monday.',
              f'The registry explicitly states that the {field} of {name} is not {distractor}.'],strict=True):
            ex.append(dict(id=name+'_'+cond,fact_id=name,condition=cond,field=field,context=ctx,question=question,
                           value=target if cond=='support' else distractor if cond=='negated' else None))
    rng.shuffle(ex)
    return ex

def earlier():return sum(V.panels(),[])+T.panel()
def codes(seed,n,used):
    rng=random.Random(seed)
    out=[]
    while len(out)<n:
        k=rng.randrange(100000,1000000)
        if k not in used:
            used.add(k)
            out.append(k)
    return out
def occupied(rows):return {int(x['fact_id'].split('-')[-1]) for x in rows}
def development():
    seen=occupied(earlier())
    return examples(codes(4501,16,seen),4502),examples(codes(4511,32,seen),4512)

def generate():
    require(not DEV.exists(),'preserve fixtures')
    T.original()
    a,b=development()
    m,t=V.load()
    DEV.mkdir(parents=True)
    def collect(rows):
        return [dict(id=r['id'],answer=r['generated']) for r in V.generate(m,t,rows,96)]
    write(DEV/'design.json',collect(a))
    print('Design examples ready',flush=True)
    pool=collect(b)
    with runner.edit_session(m,[26]):
        T.edit(m)
        pool.extend(collect(b))
    require(runner.weights_fingerprint(m)==T.FP,'restore')
    random.Random(4513).shuffle(pool)
    write(DEV/'validation.json',pool)
    print('Separate pooled validation ready',flush=True)
if __name__=='__main__':generate()
