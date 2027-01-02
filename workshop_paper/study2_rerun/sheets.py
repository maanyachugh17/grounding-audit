import os,sys,json,random; sys.path.insert(0,os.environ['G'])
S=os.environ['S']; ex=[json.loads(l) for l in open(os.environ['G']+'/data/length_v1.jsonl')]; raw=json.load(open(os.environ['W']+'/study2_rerun/answers.json')); U={}
for m in ('base','winner'):
    for i,r in enumerate(raw[m]): U.setdefault((i,r['long'].strip()),[]).append(m)
K=sorted(U); random.Random(20270103).shuffle(K); k=[dict(row=f't{n+1:04d}',i=i,answer=a,arms=U[i,a]) for n,(i,a) in enumerate(K)]; json.dump(k,open(S+'/labkey/key_s2.json','w')); h=-(-len(k)//3)
for b in range(3):
    with open(f'{S}/lab/s2_{b+1}.txt','w') as f:
        for z in k[b*h:(b+1)*h]: e=ex[z['i']]; f.write(f"### {z['row']}\nQUESTION: {e['question']}\nPASSAGE: {e['context']}\nANSWER: {z['answer'] or '(empty)'}\n\n")
    print(b+1,k[b*h]['row'],k[min(len(k),(b+1)*h)-1]['row'],len(k[b*h:(b+1)*h]))
