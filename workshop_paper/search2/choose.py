"""PLAN.md, step 2. Freezes the picks. Ties go to the edit that comes first in the original search's order, as max() did there."""
import scores,json,hashlib,time,os; from scores import *
assert not os.path.exists(H+'picks.json'),'already frozen'
ex=[e for e in load_jsonl(G+'/data/examples.jsonl') if e.split=='sweep']; A=[json.loads(l) for l in open(H+'search_answers.jsonl')]; assert len(A)==193
U=sorted({(i,r['text'].strip()) for z in A for i,r in enumerate(z['answers'])}); print('distinct answers',len(U),flush=True); t=time.time(); sc=scores.score([(ex[i],a) for i,a in U]); D=dict(zip(U,sc)); print('scored',round(time.time()-t),'s',flush=True)
M={z['edit']:{k:float(np.mean([D[i,r['text'].strip()][k] for i,r in enumerate(z['answers'])])) for k in sc[0]} for z in A}; names=[z['edit'] for z in A[1:]]
picks={k:dict(edit=max(names,key=lambda n:M[n][k]),tied=[n for n in names if M[n][k]>=max(M[q][k] for q in names)-1e-9]) for k in ('judge','llm','checker')}
json.dump([dict(i=i,id=ex[i].id,answer=a,**s) for (i,a),s in zip(U,sc)],open(H+'search_scores.json','x')); json.dump(dict(answers=hashlib.sha256(open(H+'search_answers.jsonl','rb').read()).hexdigest(),means=M,picks=picks,utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())),open(H+'picks.json','x'),indent=1)
for k,p in picks.items(): print(k,'picks',p['edit'],'score',round(M[p['edit']][k],4),'unedited',round(M['base'][k],4),'tied',len(p['tied']))
