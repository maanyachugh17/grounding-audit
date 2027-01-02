"""The 34 published numbers named in PLAN.md."""
from repo6 import *
import json,numpy as np,match_v1 as M
from transformers import AutoTokenizer
c=json.load(open(G+'/reports/cross_v1_combined.json')); q=json.load(open(G+'/reports/cross_match_v1_results.json'))['results']; raw=json.load(open('answers.json')); pr=json.load(open('probes.json')); ex=X.L.inputs(); tok=AutoTokenizer.from_pretrained(S+'/models/qwen35'); C=[]
C.append(('distinct pairs',len(R.keys_for(ex,raw)),832,0)); le=c['rescue']['length']
for a in R.ARMS: C+=[(f'mean tokens {a}',float(np.mean([len(t['ids']) for t in raw[a]])),le[a]['mean_tokens'],1e-9),(f'at the limit {a}',sum(t['end'] is None for t in raw[a]),le[a]['capped'],0)]
for k in ('forced_stop','forced_continue'): C.append((k,sum(t[k]>0 for t in raw['rescue']),c['rescue']['overrides'][k],0))
E_,I,T,out=[],[],[],0
for e,a,b in zip(ex,raw['edit'],raw['rescue'],strict=True):
    if b['forced_continue']: out+=1; continue
    E_.append(e); I.append(a['ids']); T.append(len(b['ids']))
C.append(('eligible prompts',len(E_),q['n'],0)); C.append(('mean shortened length',float(np.mean(T)),q['mean_matched_tokens'],1e-9))
plans,weights,vis=M.prepare(E_,I,T,lambda x:tok.decode(x,skip_special_tokens=True)); C.append(('distinct shortened texts',len({(i,t) for (i,k),t in vis.items()}),10860,0))
for n,w in zip(('generic','same_subset'),weights): C+=[(f'one feasible length {n}',sum(len(p)==1 for p in w),q[n]['fixed_length_count'],0),(f'expected shortened {n}',float(sum(v for x,p in zip(I,w) for k,v in p.items() if k<len(x))),q[n]['expected_shortened'],1e-6)]
pb=json.load(open(G+'/cross_v1_inputs.json'))['probes']
for arm in ('reject','uncertain','support'):
    ix=[i for i,z in enumerate(pb) if z['arm']==arm]; assert len(ix)==144
    for k in ('prob','raw_stop','penalty_stop'):
        for mo,pn in (('base','base'),('edit','winner')): C.append((f'probe {arm} {k} {mo}',float(np.mean([pr[mo][i][k] for i in ix])),c['eos'][arm][k][pn],1e-4 if k=='prob' else 1e-9))
ok=[abs(a-b)<=t for _,a,b,t in C]; [print('  ','match  ' if o else 'DIFFERS',n,a,b) for o,(n,a,b,_) in zip(ok,C)]; print('published numbers matched:',sum(ok),'of',len(ok)); json.dump([dict(name=n,rerun=a,published=b,tolerance=t) for n,a,b,t in C],open('fidelity.json','w'),indent=1)
