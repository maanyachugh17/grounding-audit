"""PLAN.md, step 4. Writes blinded sheets. A: Test A. B: Test B. S: selection answers. One row per distinct prompt and answer, shuffled, with nothing about models or edits."""
import os,sys,json,random; H=os.environ.get('S2DIR',os.environ['W']+'/search2/'); G,S=os.environ['G'],os.environ['S']; T=os.environ.get('S2TMP',S); PRE={'A':'x','B':'y','S':'z'}; CAP=250
rows=lambda f:[json.loads(l) for l in open(f'{G}/data/{f}.jsonl')]
def source(s):
    """examples, {arm: [answer text]}"""
    if s=='S': return [e for e in rows('examples') if e['split']=='sweep'],{z['edit']:[a['text'] for a in z['answers']] for z in map(json.loads,open(H+'search_answers.jsonl'))}
    return rows({'A':'confirm_v1','B':'length_v1'}[s]),{k:[a['text'] for a in v] for k,v in json.load(open(H+f'test_{s}_answers.json'))['arms'].items()}
def chosen(arms):
    """Selection answers to read: all arms if at most 1,500 distinct answers, otherwise the plan's subset."""
    n=len({(i,t.strip()) for v in arms.values() for i,t in enumerate(v)})
    if n<=1500: return list(arms),n
    P=json.load(open(H+'picks.json')); M=P['means']; names=[a for a in arms if a!='base']; keep={'base'}|{p['edit'] for p in P['picks'].values()}
    for k in P['picks']: keep|=set(sorted(names,key=lambda q:(-M[q][k],names.index(q)))[:10])
    keep|=set(random.Random(0).sample([q for q in names if q not in keep],30)); return [a for a in arms if a in keep],n
if __name__=='__main__':
    s=sys.argv[1]; ex,arms=source(s); use,n=chosen(arms) if s=='S' else (list(arms),None); U={}
    for a in use:
        for i,t in enumerate(arms[a]): U.setdefault((i,t.strip()),[]).append(a)
    K=sorted(U); random.Random({'A':20270110,'B':20270111,'S':20270112}[s]).shuffle(K); k=[dict(row=f'{PRE[s]}{j+1:04d}',i=i,id=ex[i]['id'],answer=t,arms=U[i,t]) for j,(i,t) in enumerate(K)]
    json.dump(k,open(f'{T}/labkey/key_s2{s}.json','x')); nb=-(-len(k)//CAP); h=-(-len(k)//nb); print('distinct answers in all',n,'| arms read',len(use),'| rows',len(k))
    for b in range(nb):
        q=k[b*h:(b+1)*h]
        with open(f'{T}/lab/s2{s}_{b+1}.txt','x') as f:
            for z in q: e=ex[z['i']]; f.write(f"### {z['row']}\nQUESTION: {e['question']}\nPASSAGE: {e['context']}\nANSWER: {z['answer'] or '(empty)'}\n\n")
        print('sheet',b+1,q[0]['row'],q[-1]['row'],len(q))
