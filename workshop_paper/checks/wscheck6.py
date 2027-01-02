"""Second model: every figure in workshop.tex recomputed from the ratings, scores and sensitivity files."""
import os,sys,json,csv,re,hashlib; W,G,S=os.environ['W'],os.environ['G'],os.environ['S']; H=W+'/study6_rerun/'; sys.argv=['x','none']; sys.path[:0]=[H]; os.chdir(H)
import rate; T=open(W+'/paper/workshop.tex').read(); bad=0; n=0
assert hashlib.sha256(open(H+'ratings.csv','rb').read()).hexdigest()[:16]=='c6ebb92c030f19ee','ratings changed'
def ck(w,*ss):
    global bad,n
    for s in ss:
        n+=1
        if s not in T: bad+=1; print('  FAIL',w,'|',s)
g=lambda v,d=2:f"{'+' if round(v,d)>0 else '-' if round(v,d)<0 else ''}{abs(v):.{d}f}"; I=lambda b,d=2,k=100:f"${g(k*b[0],d)}$ $[{g(k*b[1],d)}, {g(k*b[2],d)}]$"; A=lambda b,d=2:f"{abs(100*b[0]):.{d}f} points $[{abs(100*b[2]):.{d}f}, {abs(100*b[1]):.{d}f}]$"
L=rate.final(); O=rate.analyse(L,lambda *a:None); C=rate.scores(lambda *a:None) if rate.scores.__code__.co_argcount else rate.scores()
c=lambda m,t='all':O['count',m,t]
fl=c('full'); ad=c('additions'); R=list(csv.DictReader(open('ratings.csv'))); ag=sum(r['rater_a']==r['rater_b'] for r in R)
pa=sum(r['rater_a']=='1' for r in R)/len(R); pb=sum(r['rater_b']=='1' for r in R)/len(R); pe=pa*pb+(1-pa)*(1-pb); kap=(ag/len(R)-pe)/(1-pe)
ck('agreement',f"agreed on {ag} of {len(R)} distinct answers (Cohen's $\\kappa = {kap:.3f}$)"); ties=sum(r['rater_a']!=r['rater_b'] for r in R); assert ties==9; ck('ties','(Claude Opus 5.6) settled nine')
ck('totals',f"They count {fl[0]} correct answers before the edit and {fl[1]} after it, a change of {I(O['loss','full','all']).replace('$ $[',' $ points $[',1).replace(' $ points','$ points')}",f"On the second model they count {fl[0]} and {fl[1]}, where the original review has 297 and 274")
by=[c('full',t) for t in ('supporting','insufficient','contradicting')]; ck('by type',f"ours are {by[0][0]}, {by[1][0]} and {by[2][0]} before the edit and {by[0][1]}, {by[1][1]} and {by[2][1]} after it",'144, 109 and 44 before it and 144, 91 and 39 after it')
for v,t in (('checker_v3',1),('checker_v2',2)):
    for k,lab in (('full','144, second & Full rule'),('additions','     model & Additions allowed')):
        z=O[v,k]; cc=fl if k=='full' else ad; ck('table '+v,f"{lab} & ${cc[0]} \\to {cc[1]}$ & ${z['fp'][0]} \\to {z['fp'][1]}$ & ${z['ff'][0]} \\to {z['ff'][1]}$ & {I(z['gap'])}") 
s=C['checker_v3','all'][2]; j=C['judge','all'][2]; ck('main table row',f"2nd model (128) & $297 \\to 274$ & $-5.32$ $[-8.33, -2.55]$ & {I(s)} & {I(j,3,1)}"); ck('checker fall',f"Reviewed correctness fell by 5.32 points, the checker by {abs(100*s[0]):.2f}")
si=C['checker_v3','insufficient'][2]; ji=C['judge','insufficient'][2]; ck('insufficient',f"by {A(si)}, and so did the judge, by {abs(ji[0]):.3f} $[{abs(ji[2]):.3f}, {abs(ji[1]):.3f}]$")
M=json.load(open('markdown.json'))['study6_rerun']; a,b=M['as scored'],M['asterisks removed']; raw=json.load(open('answers.json')); tx=lambda q:q if isinstance(q,str) else q['text']; st=[sum('*' in tx(q) for q in raw[m]) for m in ('base','edit')]
ck('asterisks',f"{st[0]} contain asterisks before the edit and {st[1]} after it",f"passes {b['counts'][0]} answers before the edit and {b['counts'][1]} after it, where it had passed {a['counts'][0]} and {a['counts'][1]}",f"wrong fails drop from {a['full']['wf'][0]} and {a['full']['wf'][1]} to {b['full']['wf'][0]} and {b['full']['wf'][1]}",f"wrong passes rise from {a['full']['wp'][0]} and {a['full']['wp'][1]} to {b['full']['wp'][0]} and {b['full']['wp'][1]}")
f=b['full']['gap']; d=b['additions']['gap']; x=b['change']; ck('asterisk gaps',f"it then understates the loss by {100*f[0]:.2f} points $[{100*f[1]:.2f}, {100*f[2]:.2f}]$ under the full rule, though not clearly with additions allowed",f"shrinks from ${g(100*a['change'][0])}$ to ${g(100*x[0])}$ points",f"${g(100*f[0])}$ points $[{g(100*f[1])}, {g(100*f[2])}]$, or {I(d)} with additions allowed")
J=json.load(open('markdown_judge.json')); ck('judge asterisks',f"{I(J['asterisks removed']['all']['change'],3,1)} without the asterisks and {I(J['as scored']['all']['change'],3,1)} with them")
for stn in ('study1_rerun','study2_rerun'): assert not any('*' in json.dumps(v) for v in json.load(open(f'{W}/{stn}/answers.json')).values())
eg=[r for r,z in rate.k.items() if re.search(r'e\.g\.',z['answer'])]; assert len(eg)==7 and all(rate.k[r]['arms']==['winner'] for r in eg) and [L[r][0] for r in eg].count(1)==4
for v,w in (((1,'-'),'all seven as correct gives a gap of'),((0,'G'),'all seven as wrong gives')):
    q=dict(L); q.update({r:v for r in eg}); z=rate.analyse(q,lambda *a:None)['checker_v3','additions']['gap']; ck('e.g. answers',(f"{w} ${g(100*z[0])}$ points $[{g(100*z[1])}, {g(100*z[2])}]$" if v[0] else f"{w} {I(z)}"))
F=json.load(open('fidelity.json')); assert len(F)==34 and max(abs(z['rerun']-z['published']) for z in F)<1e-5; ck('recreation','All 34 numbers that we compared','within 0.00001')
ex=[json.loads(l) for l in open(G+'/data/length_v1.jsonl')]; ck('quote','``is **not** Oscar Wilde'); assert any('is **not** Oscar Wilde' in tx(q) for q in raw['base']+raw['edit'])
print('second-model checks',n,'failed',bad)
