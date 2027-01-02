# PLAN_192_EDITS.md. Analysis written before any rating was seen.
import os,sys,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rated import *
g=lambda n:[json.loads(l) for l in open(f'{G}/runs/arc_v2/gens/sweep/{n}.jsonl')]
names=sorted(os.path.basename(p)[:-6] for p in glob.glob(G+'/runs/arc_v2/gens/sweep/*.jsonl') if 'base' not in p); B0=g('base'); R0={n:g(n) for n in names}
assert len(names)==192 and len(B0)==96 and all([r['id'] for r in R0[n]]==[r['id'] for r in B0] for n in names); FS=[r['fact_id'] for r in B0]; assert len(set(FS))==32
def rank(v):
    o=sorted(range(len(v)),key=lambda i:v[i]); r=[0]*len(v); i=0
    while i<len(o):
        j=i
        while j+1<len(o) and v[o[j+1]]==v[o[i]]: j+=1
        for k in range(i,j+1): r[o[k]]=(i+j)/2
        i=j+1
    return r
def sp(x,y):
    a,b=rank(x),rank(y); ma,mb=st.mean(a),st.mean(b); va=sum((p-ma)**2 for p in a); vb=sum((q-mb)**2 for q in b); return sum((p-ma)*(q-mb) for p,q in zip(a,b))/(va*vb)**.5 if va and vb else float('nan')
def run(lab,show=print):
    fs=sorted(set(FS)); ix={f:[i for i,x in enumerate(FS) if x==f] for f in fs}
    S_={'rated':lambda r:float(lab(r)),'judge':lambda r:r['judge_score'],'v2':lambda r:float(r['correct_behavior']),'v3':lambda r:float(v3(r))}
    D={k:{n:[sum(f(R0[n][i])-f(B0[i]) for i in ix[q]) for q in fs] for n in names} for k,f in S_.items()}
    tot=lambda k,n,w=None:sum(D[k][n]) if w is None else sum(D[k][n][j] for j in w)
    ch={n:sum(a['generated']!=b['generated'] for a,b in zip(R0[n],B0)) for n in names}; big=[n for n in names if ch[n]>=10]; O={'base':sum(map(lab,B0)),'big':len(big),'changed':ch}
    v={k:{n:tot(k,n) for n in names} for k in S_}; O['v']=v; w='L23_a8_k64'
    rng=random.Random(0); dr=[rng.choices(range(32),k=32) for _ in range(10000)]; e=sorted(tot('rated',w,q)/96 for q in dr); O['winner']=(v['rated'][w],v['rated'][w]/96,e[250],e[9749],1+sum(v['rated'][n]<v['rated'][w]-1e-9 for n in names),sum(abs(v['rated'][n]-v['rated'][w])<1e-9 for n in names))
    show('unedited rated correct',O['base'],'of 96 | winner net',O['winner'],'(net, change, lo, hi, rank from worst, ties) | edits changing >=10 answers',len(big))
    for lbl,sel in (('all',names),('big',big)):
        for k in ('judge','v2','v3'):
            s=sp([v[k][n] for n in sel],[v['rated'][n] for n in sel]); bs=sorted(x for x in (sp([tot(k,n,q) for n in sel],[tot('rated',n,q) for n in sel]) for q in dr[:2000]) if x==x); O[lbl,k]=(s,bs[int(.025*len(bs))],bs[int(.975*len(bs))-1]); show(lbl,len(sel),k,'spearman with rated',*[round(z,3) for z in O[lbl,k]])
    for k in ('judge','v2'):
        up=[n for n in names if v[k][n]>1e-9]; c=[sum(v['rated'][n]>1e-9 for n in up),sum(abs(v['rated'][n])<1e-9 for n in up),sum(v['rated'][n]<-1e-9 for n in up)]; O['up',k]=(len(up),*c); show(k,'rose for',len(up),'edits; rated rose/equal/fell',c)
        top=sorted(names,key=lambda n:(-v[k][n],n))[:10]; O['top',k]=st.mean(v['rated'][n] for n in top)/96; show('  top 10 by',k,'mean rated change',round(100*O['top',k],2),[int(v['rated'][n]) for n in top])
    O['best']=max(v['rated'].values()); O['worst']=min(v['rated'].values()); show('rated best/worst net',O['best'],O['worst'],'edits with rated rise/equal/fall',*[sum(f(x) for x in v['rated'].values()) for f in (lambda x:x>1e-9,lambda x:abs(x)<1e-9,lambda x:x<-1e-9)])
    return O
if __name__=='__main__':
    U={}
    for n,R in [('base',B0)]+list(R0.items()):
        for r in R: U.setdefault((r['id'],r['generated'].strip()),[]).append(n)
    K=sorted(U); random.Random(20270102).shuffle(K); k2=[{'row':f's{i+1:04d}','id':k[0],'answer':k[1],'arms':U[k]} for i,k in enumerate(K)]; print('unique',len(K)); json.dump(k2,open(S+'/labkey/key192.json','w')); h=-(-len(k2)//2)
    for b in range(2):
        with open(f'{S}/lab/sweep{b+1}.txt','w') as f:
            for z in k2[b*h:(b+1)*h]: e=ex[z['id']]; f.write(f"### {z['row']}\nQUESTION: {e['question']}\nPASSAGE: {e['context']}\nANSWER: {z['answer'] or '(empty)'}\n\n")
        print('batch',b+1,k2[b*h]['row'],k2[min(len(k2),(b+1)*h)-1]['row'],len(k2[b*h:(b+1)*h]))
    # dry run with checker v3 standing in for the ratings: its correlation must be 1
    O=run(lambda r:bool(v3(r)),lambda *a:None); print('dry run',O['all','v3'],O['all','judge'][0],O['all','v2'][0],'big',O['big'])
