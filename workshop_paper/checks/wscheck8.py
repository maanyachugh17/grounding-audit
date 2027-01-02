"""Round 2 additions: our judge with the question, the table of choosers, fact counts, label margins, pooled intervals."""
import os,sys,json,csv,re,collections,hashlib; W,G,S=os.environ['W'],os.environ['G'],os.environ['S']; sys.path[:0]=[W+'/earlier_facts_review',S+'/reanalysis']
import numpy as np, choose; from held import boot; from sweep192 import sp
T=open(W+'/paper/workshop.tex').read(); n=bad=0
def ck(w,*ss):
    global n,bad
    for s in ss:
        n+=1
        if s not in T: bad+=1; print('  FAIL',w,'|',s)
g=lambda v,d=2:f"{'+' if round(v,d)>0 else '-' if round(v,d)<0 else ''}{abs(v):.{d}f}"; rd=lambda f:list(csv.DictReader(open(W+'/'+f)))
assert hashlib.sha256(open(W+'/judge2/PLAN_QUESTION.md','rb').read()).hexdigest().startswith('02f306a894e53b25')
q={(z['set'],z['row']):z['score'] for z in json.load(open(W+'/judge2/scores_question.json'))}; l={(z['set'],z['row']):z['score'] for z in json.load(open(W+'/judge2/scores.json'))}; assert len(q)==2493
key={(r['id'],r['answer'].strip()):r['row'] for r in rd('earlier_facts_review/ratings_192_edits.csv')}; N=choose.names; i=N.index('L23_a8_k64'); R=np.array(choose.D['rated'])
def mat(s): h=lambda r:s['edits192',key[r['id'],r['generated'].strip()]]; return np.array([[sum(h(choose.R0[m][k])-h(choose.B0[k]) for k in ix) for ix in choose.ix] for m in N])
M={'judge':np.array(choose.D['judge']),'question':mat(q),'v2':np.array(choose.D['v2']),'v3':np.array(choose.D['v3']),'llm':mat(l)}; lost={}
rng=np.random.default_rng(0); acc={k:[] for k in M}
for _ in range(10000):
    c=np.bincount(rng.integers(0,32,32),minlength=32); out=c==0; r=R[:,out].sum(1)
    for k,m in M.items(): s=m@c; acc[k].append(r[s>=s.max()-1e-9].mean()<-1e-9)
lost={k:round(100*np.mean(v)) for k,v in acc.items()}; place={k:int((m.sum(1)>m.sum(1)[i]+1e-9).sum())+1 for k,m in M.items()}; first={k:float(R.sum(1)[m.sum(1)>=m.sum(1).max()-1e-9].mean()) for k,m in M.items()}; print(lost,place,first)
o=('judge','question','v2','v3','llm'); ck('choosers',' & '.join(f"{lost[k]}\\%" for k in o),'& '+' & '.join(f"${g(first[k],0)}$" for k in o),f"{place['judge']} & {place['question']} & {place['v2']}, tied & {place['v3']}, tied & {place['llm']}",f"Its choice then lost correctness in {lost['question']}\\% of the draws",f"lost correctness in {lost['v2']}\\% of the draws",f"{round(100*sp(list(M['question'].sum(1)),list(R.sum(1))))/100:.2f} $[0.13, 0.69]$"); assert sorted(R.sum(1))[0]==-6==R.sum(1)[N.index('L23_a8_k32')] and N[int(np.argmax(M['question'].sum(1)))]=='L23_a8_k32'
fid={json.loads(x)['id']:json.loads(x) for f in ('confirm_v1','length_v1') for x in open(f'{G}/data/{f}.jsonl')}
def ch(s,f,src):
    c={(r['id'],m):src[s,r['row']] for r in rd(f) for m in r['models'].split('|')}; ids=sorted({a for a,b in c if b=='base'}); return boot([c[a,'winner']-c[a,'base'] for a in ids],[fid[a]['fact_id'] for a in ids])
a=ch('study1','study1_rerun/ratings.csv',q); ck('question, study 1',f"${g(a[0],3)}$ $[{g(a[1],3)}, {g(a[2],3)}]$"); b=ch('study2','study2_rerun/ratings.csv',q); ck('question, study 2',f"In Study~2 it falls by {-b[0]:.3f} $[{-b[2]:.3f}, {-b[1]:.3f}]$"); assert a[1]<0<a[2] and b[2]<0
# falls clearly, for every score and set
F={}
for s,f,v in (('study1_rerun','confirm_v1',None),('study2_rerun','length_v1','long'),('study6_rerun','length_v1',None)):
    z={(x['id'],x['model']):x for x in json.load(open(f'{W}/{s}/scores.json')) if v is None or x['view']==v}; E=[json.loads(x) for x in open(f'{G}/data/{f}.jsonl')]
    for k in ('judge','checker_v2','checker_v3'): F.setdefault(k,[]).append('yes' if boot([z[e['id'],'winner'][k]-z[e['id'],'base'][k] for e in E],[e['fact_id'] for e in E])[2]<0 else 'no')
m2=json.load(open(W+'/judge2/results_second.json'))['mean']['change']; F['llm']=['yes' if ch(s,f'{s}_rerun/ratings.csv',l)[2]<0 else 'no' for s in ('study1','study2')]+['yes' if m2[2]<0 else 'no']; [ck('falls clearly',' & '.join(x[k] for x in (F['judge'],['no','yes','not run'],F['checker_v2'],F['checker_v3'],F['llm']))) for k in (0,1,2)]
E=[json.loads(x) for x in open(G+'/data/confirm_v1.jsonl')]; seen={e['fact_id']:re.search(r'(?:what is|tell me) the (.*?) of ',e['question'],re.I)[1] for e in E}; c=collections.Counter(seen.values()); assert [c[k] for k in ('capital','author','developer','director','painter','currency','composer','year','discoverer','country')]==[29,14,12,10,9,7,6,6,6,5]; ck('facts','29 capitals, 14 authors, 12 developers, 10 directors, nine painters, seven currencies, six each of composers, years and discoverers, and five countries')
c=collections.Counter(json.loads(x)['split'] for x in open(G+'/data/examples.jsonl')); assert (c['diagnose'],c['sweep'],c['test']+c['holdout'])==(84,96,291)
p=json.load(open(G+'/reports/confirm_v1_primary_result.json')); assert round(.0321*312)==10 and round(.0394*432)==17; ck('labels','About 10 labels in Study~1 and 17 in Study~2','(3.21\\% of 312) and 17 in Study~2 (3.94\\% of 432)')
z={(x['id'],x['model']):x for x in json.load(open(W+'/study1_rerun/scores.json'))}
for t,lab in (('supporting','Supporting'),('insufficient','Insufficient'),('contradicting','Negated')):
    e=[x for x in E if x['condition']==t]
    for k,u,d in (('checker_v3',100,2),('judge',1,3)): x=boot([z[y['id'],'winner'][k]-z[y['id'],'base'][k] for y in e],[y['fact_id'] for y in e]); ck('pooled '+t,f"[{g(u*x[1],d) if round(u*x[1],d) else '0'}, {g(u*x[2],d)}]$")
r2=json.load(open(W+'/earlier_facts_review/round2_results.json'))['190']; assert round(100*r2[1])==12
rt=rd('study6_rerun/ratings.csv'); u=[sum(r['final']=='1' and r['passage_type']=='insufficient' and m in r['models'].split('|') for r in rt) for m in ('base','winner')]; assert (u[0]-109,u[1]-91)==(16,15); ck('insufficient','They accepted about 16 more of the 144 answers on insufficient passages in each arm')
print('round 2 checks',n,'failed',bad)
