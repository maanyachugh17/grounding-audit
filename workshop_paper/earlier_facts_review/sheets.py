import os,sys,json,random,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from held import *
S=os.environ['S']; arms={'base':B,'edited':W}; arms.update({f'{m}_s0':load(f'ctrl_{m}_s0') for m in ('random_direction','random_columns','random_layers','fully_random')})
U={}
for a,R in arms.items():
    for r in R: U.setdefault((r['id'],r['generated'].strip()),[]).append(a)
K=sorted(U); random.Random(20270101).shuffle(K); print('unique pairs',len(K),'per arm new',{a:sum(U[k]==[a] for k in K) for a in arms})
key=[]; n=3; size=-(-len(K)//n)
for i,k in enumerate(K): key.append({'row':f'r{i+1:04d}','id':k[0],'answer':k[1],'arms':U[k]})
for b in range(n):
    with open(f'{S}/lab/batch{b+1}.txt','w') as f:
        for z in key[b*size:(b+1)*size]:
            e=ex[z['id']]; f.write(f"### {z['row']}\nQUESTION: {e['question']}\nPASSAGE: {e['context']}\nANSWER: {z['answer'] or '(empty)'}\n\n")
    print('batch',b+1,len(key[b*size:(b+1)*size]),'words',len(open(f'{S}/lab/batch{b+1}.txt').read().split()))
json.dump(key,open(S+'/labkey/key.json','w')); print('key sha',hashlib.sha256(open(S+'/labkey/key.json','rb').read()).hexdigest()[:16])
