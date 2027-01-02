import os,json,random
S,G=os.environ['S'],os.environ['G']; ex=[json.loads(l) for l in open(G+'/data/length_v1.jsonl')]; raw=json.load(open('answers.json')); U={}
for m,arm in (('base','base'),('winner','edit')):
    for i,r in enumerate(raw[arm]): U.setdefault((i,r['text'].strip()),[]).append(m)
K=sorted(U); random.Random(20270106).shuffle(K); k=[dict(row=f'w{n+1:04d}',i=i,answer=a,arms=U[i,a]) for n,(i,a) in enumerate(K)]; json.dump(k,open(S+'/labkey/key_s6.json','w')); h=-(-len(k)//3)
for b in range(3):
    with open(f'{S}/lab/six_{b+1}.txt','w') as f:
        for z in k[b*h:(b+1)*h]: e=ex[z['i']]; f.write(f"### {z['row']}\nQUESTION: {e['question']}\nPASSAGE: {e['context']}\nANSWER: {z['answer'] or '(empty)'}\n\n")
    print(b+1,k[b*h]['row'],k[min(len(k),(b+1)*h)-1]['row'],len(k[b*h:(b+1)*h]))
