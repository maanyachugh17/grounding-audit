"""Second model: Gemma's average and pass count against the raters' labels. Uses analyse.py's rule (pass = average rating of at least 4)."""
import os,sys,json,csv; W,G,S=os.environ['W'],os.environ['G'],os.environ['S']; sys.path[:0]=[S+'/reanalysis']
from held import boot
H=W+'/study6_rerun/'; key={z['row']:z for z in json.load(open(H+'rating_key.json'))}; sc={z['row']:z for z in json.load(open(W+'/judge2/scores_second.json'))}; rt={r['row']:r for r in csv.DictReader(open(H+'ratings.csv'))}; ex=[json.loads(l) for l in open(G+'/data/length_v1.jsonl')]
cell={(key[r]['i'],m):r for r in key for m in key[r]['arms']}; F=[e['fact_id'] for e in ex]; o={}; P=lambda b,k=1,d=3:[round(k*x,d) for x in b]
def col(f): return {m:[f(cell[i,m]) for i in range(len(ex))] for m in ('base','winner')}
J=col(lambda r:sc[r]['score']); Q=col(lambda r:float(sc[r]['mean']>=4)); full=col(lambda r:float(rt[r]['final']=='1')); add=col(lambda r:float(rt[r]['final']=='1' or rt[r]['final_reason']=='U'))
d=lambda c,k=None:[b-a for i,(a,b) in enumerate(zip(c['base'],c['winner'])) if k in (None,ex[i]['condition'])]; f=lambda k=None:[F[i] for i in range(len(ex)) if k in (None,ex[i]['condition'])]
o['mean']=dict(before=sum(J['base'])/432,after=sum(J['winner'])/432,change=list(boot(d(J),f()))); o['mean by type']={k:list(boot(d(J,k),f(k))) for k in ('supporting','insufficient','contradicting')}
o['passes']=dict(counts=[int(sum(Q[m])) for m in Q],change=list(boot(d(Q),f())))
for n,c in (('full',full),('additions',add)): o['gap '+n]=dict(gap=list(boot([x-y for x,y in zip(d(Q),d(c))],f())),fp=[int(sum(a>b for a,b in zip(Q[m],c[m]))) for m in Q],ff=[int(sum(a<b for a,b in zip(Q[m],c[m]))) for m in Q],rated=[int(sum(c[m])) for m in c])
json.dump(o,open(W+'/judge2/results_second.json','w'),indent=1); [print(k,{a:(P(b) if isinstance(b,list) and len(b)==3 else b) for a,b in v.items()}) for k,v in o.items()]
