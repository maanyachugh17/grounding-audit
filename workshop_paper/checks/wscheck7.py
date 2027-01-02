"""LLM judge: figures in workshop.tex recomputed from scores.json and the ratings, without analyse.py's output."""
import os,sys,json,csv,hashlib; W,G,S=os.environ['W'],os.environ['G'],os.environ['S']; sys.path[:0]=[W+'/earlier_facts_review',S+'/reanalysis']
import numpy as np, choose; from held import boot; from sweep192 import sp
T=open(W+'/paper/workshop.tex').read(); n=bad=0
assert hashlib.sha256(open(W+'/judge2/PLAN.md','rb').read()).hexdigest().startswith('d45f7a5ba7ce51fd'),'plan changed'
def ck(w,*ss):
    global n,bad
    for s in ss:
        n+=1
        if s not in T: bad+=1; print('  FAIL',w,'|',s)
g=lambda v,d=2:f"{'+' if round(v,d)>0 else '-' if round(v,d)<0 else ''}{abs(v):.{d}f}"; I=lambda q,d=2,k=100:f"${g(k*q[0],d)}$ $[{g(k*q[1],d)}, {g(k*q[2],d)}]$"; A=lambda q,d,k=1:f"{abs(k*q[0]):.{d}f} $[{abs(k*q[2]):.{d}f}, {abs(k*q[1]):.{d}f}]$"
sc={(z['set'],z['row']):z for z in json.load(open(W+'/judge2/scores.json'))}; assert len(sc)==2493 and min(z['mass'] for z in sc.values())>.99; z2=json.load(open(W+'/judge2/scores_second.json')); assert len(z2)==753 and min(z['mass'] for z in z2)>.99 and round((3209+1105)/60)==72; ck('count','2,493 from the first model and then 753 from the second','at least 99\\% of the probability'); rd=lambda f:list(csv.DictReader(open(W+'/'+f)))
fid={json.loads(l)['id']:json.loads(l)['fact_id'] for f in ('confirm_v1','length_v1') for l in open(f'{G}/data/{f}.jsonl')}; ag=tot=0
for s,lab,N in (('study1','Study~1',312),('study2','Study~2',432)):
    c={}
    for r in rd(s+'_rerun/ratings.csv'):
        z=sc[s,r['row']]
        for m in r['models'].split('|'):
            if m in ('base','winner'): c[r['id'],m]=(z['score'],float(z['mean']>=4),float(r['final']=='1'),float(r['final']=='1' or r['final_reason']=='U'))
    ids=sorted({i for i,_ in c}); assert len(ids)==N; F=[fid[i] for i in ids]; col=lambda k:[[c[i,m][k] for i in ids] for m in ('base','winner')]; d=lambda k:[b-a for a,b in zip(*col(k))]; m=boot(d(0),F); p=[int(sum(v)) for v in col(1)]; ag+=sum(c[i,q][1]==c[i,q][2] for i in ids for q in ('base','winner')); tot+=2*N
    ck(s,f"{lab} & Full rule & {I(m,3,1)} & ${p[0]} \\to {p[1]}$")
    for k,l in ((2,f'{lab} & Full rule'),(3,'     & Additions')):
        q=boot([x-y for x,y in zip(d(1),d(k))],F); rt=[int(sum(v)) for v in col(k)]; wp=[int(sum(a>b for a,b in zip(x,y))) for x,y in zip(col(1),col(k))]; wf=[int(sum(a<b for a,b in zip(x,y))) for x,y in zip(col(1),col(k))]; ck(s+' gap',f"${rt[0]} \\to {rt[1]}$ & ${wp[0]} \\to {wp[1]}$ & ${wf[0]} \\to {wf[1]}$ & {I(q)}")
        if s=='study2' and k==2: ck('understates',f"it understates the loss in Study~2 by {100*q[0]:.2f} points $[{100*q[1]:.2f}, {100*q[2]:.2f}]$")
        if s=='study1' and k==3: ck('overstates',f"overstates the loss in Study~1 by {-100*q[0]:.2f} points $[{-100*q[2]:.2f}, {-100*q[1]:.2f}]$")
assert round(100*ag/tot)==98; ck('wrong passes, second model','it still passes 16 failing answers from the edited model and none from the original'); ck('agreement','matches about 98\\% of their labels in the two studies'); print('agreement with the raters',ag,tot)
t={(r['id'],r['answer'].strip()):sc['edits192',r['row']]['score'] for r in rd('earlier_facts_review/ratings_192_edits.csv')}; h=lambda R:sum(t[r['id'],r['generated'].strip()] for r in R); b=h(choose.B0); J=[h(choose.R0[q])-b for q in choose.names]; R_=[float(x) for x in np.array(choose.D['rated']).sum(1)]
i=choose.names.index('L23_a8_k64'); top=max(range(192),key=lambda q:J[q]); assert sum(x<J[i]-1e-9 for x in J)==0 and choose.names[top]=='L13_a8_k64' and R_[top]==5 and sorted(R_)[1]==R_[i]; up=[q for q in range(192) if J[q]>1e-9]; assert len(up)==86 and not any(R_[q]<-1e-9 for q in up)
ck('choice','the LLM judge ranks the edit we had chosen last','none of the 86 edits whose score it raised lost any correct answers',f"Of these, {sum(R_[q]>1e-9 for q in up)} gained correct answers, {sum(abs(R_[q])<1e-9 for q in up)} kept the same number and none lost any",f"Spearman correlation of {sp(J,R_):.2f}",'changes layer 13 with $\\alpha = 8$ and $k = 64$')
s1=[r for r in rd('study1_rerun/ratings.csv') if 'The Stranger was written by American author Henry James' in r['answer']]; v=sorted(round(sc['study1',r['row']]['score'],3) for r in s1); assert v==[.001,.04],v; None
v3=np.array(choose.D['v3']).sum(1); assert sum(v3>v3[i]+1e-9)+1==19; ck('table','& 1 & 2 & 83, tied & 19, tied & 192','the raters put the chosen edit 191st')
p=W+'/judge2/results_second.json'
if os.path.exists(p):
    z=json.load(open(p)); ck('second model',f"{I(z['mean']['change'],3,1)} & ${z['passes']['counts'][0]} \\to {z['passes']['counts'][1]}$",I(z['gap full']['gap']),I(z['gap additions']['gap'])); m=z['mean']['change']; pc=z['passes']; c_=pc['change']; ck('second model text',f"moves by only ${g(m[0],3)}$ $[{g(m[1],3)}, {g(m[2],3)}]$",f"by {-100*c_[0]:.2f} points $[{-100*c_[2]:.2f}, {-100*c_[1]:.2f}]$",f"passes {z['gap full']['fp'][1]} failing answers from the edited model and none from the unedited one",'313 and 291'); assert z['gap full']['fp']==[0,16] and m[2]>0>m[1]
print('LLM-judge checks',n,'failed',bad)
