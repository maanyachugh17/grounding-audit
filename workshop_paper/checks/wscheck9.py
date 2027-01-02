"""Round 3 numbers in the main text, recomputed from stored answers and labels where a second route exists, otherwise read from the result files."""
import os,sys,json,csv,collections,hashlib; W,G,S=os.environ['W'],os.environ['G'],os.environ['S']; sys.path[:0]=[W+'/earlier_facts_review',S+'/reanalysis']
import numpy as np; from scipy.stats import spearmanr
import choose; from held import boot
T=open(W+'/paper/workshop.tex').read(); n=bad=0
def ck(w,*ss):
    global n,bad
    for s in ss:
        n+=1
        if s not in T: bad+=1; print('  FAIL',w,'|',s)
J=lambda f:json.load(open(W+'/'+f)); N=choose.names; i=N.index('L23_a8_k64'); R=np.array(choose.D['rated']); Jd=np.array(choose.D['judge'])
L={(r['id'],r['answer'].strip()):r for r in csv.DictReader(open(W+'/earlier_facts_review/ratings_192_edits.csv'))}; l=lambda r:L[r['id'],r['generated'].strip()]; ok=lambda r:l(r)['final']=='1'; add=lambda r:ok(r) or l(r)['final_reason']=='U'
B,E=choose.B0,choose.R0[N[i]]; cnt={m:sum(add(r) for r in choose.R0[m]) for m in N}; assert sum(map(add,B))==38 and cnt[N[i]]==34==min(cnt.values()) and sorted(cnt.values())[3]>34; ck('additions','it still goes from 38 to 34, and no candidate does worse','Two other candidates also end at 34 and none is lower')
b=boot([int(ok(e))-int(ok(x)) for x,e in zip(B,E)],[choose.FS[k] for k in range(96)]); ck('loss',f"a loss of {-100*b[0]:.1f} points $[{100*b[1]:.1f}, {abs(100*b[2]):.1f}]$")
both=[k for k in range(96) if not ok(B[k]) and not ok(E[k])]; d=[E[k]['judge_score']-B[k]['judge_score'] for k in range(96)]; w=lambda r:len(r['generated'].split()); s1,s0=sum(d[k] for k in both),sum(d); assert len(both)==56 and s1>s0>0 and s0-s1<0; ck('gain','On 56 of the 96 prompts','more than the whole gain',f"grew from {np.mean([w(B[k]) for k in both]):.0f} words to {np.mean([w(E[k]) for k in both]):.0f} on average",f"These prompts add {s1/96:.3f} to the mean",f"rises on {sum(d[k]>0 for k in both)} of them"); assert np.mean([d[k] for k in both])>0 and abs(s0/96-.063)<.001
m=np.mean([w(r) for r in E]); assert 2.8<m/np.mean([w(r) for r in B])<3.5; ck('length','roughly tripled in length on the selection prompts')
rng=np.random.default_rng(11); h=[]; hr=[]; neg=[]   # other seed and scipy's Spearman
for _ in range(1000):
    p=rng.permutation(32); 
    for a,c in ((p[:16],p[16:]),(p[16:],p[:16])): y=R[:,c].sum(1); h.append(spearmanr(Jd[:,a].sum(1),y)[0]); hr.append(spearmanr(R[:,a].sum(1),y)[0]); neg.append(y[i]<-1e-9)
q=J('earlier_facts_review/round3c_results.json'); print('split halves, other seed',np.round([np.median(h),np.median(hr),np.mean(neg)],3)); assert abs(np.median(h)-.018)<.015 and abs(np.median(hr)-.14)<.015 and abs(np.mean(neg)-.946)<.01; ck('halves','the median correlation over random halves is 0.02','The ratings themselves reach only 0.14','it appears in 95\\% of the halves','0.02 $[-0.18, +0.16]$','0.14 $[-0.03, +0.25]$')
f=np.sort(abs(R).sum(0))[::-1]; ck('five facts',f"five facts account for {100*f[:5].sum()/f.sum():.0f}\\% of all the changes",f"Only {(f>0).sum()} of the 32 facts ever change"); ck('facts',f"loses correct answers on {['','','','','','','six','seven'][int((R[i]<0).sum())] if 0 else int((R[i]<0).sum())} facts and gains on {int((R[i]>0).sum())}")
z=list(csv.DictReader(open(W+'/study2_rerun/ratings.csv'))); fid={json.loads(x)['id']:json.loads(x) for x in open(G+'/data/length_v1.jsonl')}; c={(r['id'],m):r for r in z for m in r['models'].split('|')}; net=collections.Counter()
for k,e in fid.items(): net[next(t for t in ('author','director','atomic','capital') if t in e['question'])]+=int(c[k,'winner']['final']=='1')-int(c[k,'base']['final']=='1')
print(dict(net)); assert net['author']+net['director']==-38 and sum(net.values())==-41; ck('topics','38 of the 41 net lost answers at 128 tokens came from the authors and directors')
new=[k for k in fid if c[k,'base']['final']=='1' and c[k,'winner']['final']!='1']; g=collections.Counter(c[k,'winner']['final_reason'] for k in new); print(len(new),g); assert len(new)==42 and g['X']==11; ck('incoherent','11 of the 42 newly failed answers were incoherent')
p=J('judge2/results_second.json'); v=p['passes']['change']; ck('LLM passes',f"falls by {-100*v[0]:.2f} points $[{-100*v[2]:.2f}, {-100*v[1]:.2f}]$ against the raters' 5.09"); r=J('judge2/results.json'); assert all(r[s]['passch'][2]<0 for s in ('study1','study2'))
ck('LLM first choice','Its first choice gained five correct answers','Both versions of the checker chose that same edit'); V={k:np.array(choose.D[k]).sum(1) for k in ('v2','v3')}; assert all([N[a] for a in np.flatnonzero(x>=x.max()-1e-9)]==['L13_a8_k64'] for x in V.values()) and r['picks'][0][0]=='L13_a8_k64'
t=J('earlier_facts_review/round3d_results.json'); gg=lambda x,d:f"{x:+.{d}f}" if round(x,d) else f"{0:.{d}f}"
for k,x in t.items():
    if '|' in k: u,dd=(1,3) if k.endswith('judge') else (100,2); ck(k,f"${gg(u*x[0],dd)}$ $[{gg(u*x[1],dd)}, {gg(u*x[2],dd)}]$")
assert t['study6_rerun|insufficient|checker'][2]<0 and t['study6_rerun|insufficient|judge'][2]<0 and t['study6_rerun|insufficient|rated'][2]<0
print('round 3 checks',n,'failed',bad)
