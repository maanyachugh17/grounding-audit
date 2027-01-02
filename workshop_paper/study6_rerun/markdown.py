"""Added after the ratings. The second model writes Markdown, and the checker matches plain strings. Removes the asterisks, scores again with checker v3 and repeats the planned comparison. Also applied to Studies 1 and 2."""
import sys,os,json,csv; sys.argv=['x','none']; sys.path.insert(0,os.environ['G']); import rate
from held import boot
from judge import GroundTruthChecker as K
from data import load_jsonl
W,G=os.environ['W'],os.environ['G']; P2=lambda b:[round(100*x,2) for x in b]; clean=lambda a:a.replace('*','')
def go(st,data,pick,keyrow):
    ex=load_jsonl(f'{G}/data/{data}.jsonl'); raw=json.load(open(f'{W}/{st}/answers.json')); arm={'base':'base','winner':'winner' if 'winner' in raw else 'edit'}; lab={(r['id'],r['answer'].strip()):(int(r['final']),r['final_reason']) for r in csv.DictReader(open(f'{W}/{st}/ratings.csv'))}; F=[e.fact_id for e in ex]; o={}
    A={m:[pick(a) for a in raw[arm[m]]] for m in arm}; print(st,'answers with asterisks',{m:sum('*' in a for a in A[m]) for m in A})
    for nm,f in (('as scored',lambda a:a),('asterisks removed',clean)):
        s={m:[float(K.check(e,f(a))['correct_behavior']) for e,a in zip(ex,A[m])] for m in A}; by={c:[int(sum(x for x,e in zip(s[m],ex) if e.condition==c)) for m in s] for c in ('supporting','insufficient','contradicting')}
        r=dict(counts=[int(sum(s[m])) for m in s],by=by,change=boot([b-a for a,b in zip(s['base'],s['winner'])],F))
        for k,ok in (('full',lambda v:float(v[0])),('additions',lambda v:float(v[0]==1 or v[1]=='U'))):
            g={m:[ok(lab[e.id,a.strip()]) for e,a in zip(ex,A[m])] for m in A}; r[k]=dict(gap=boot([(d-c)-(y-x) for c,d,x,y in zip(s['base'],s['winner'],g['base'],g['winner'])],F),wp=[int(sum(a>b for a,b in zip(s[m],g[m]))) for m in s],wf=[int(sum(a<b for a,b in zip(s[m],g[m]))) for m in s])
        o[nm]=r; print('  ',nm,r['counts'],by,'change',P2(r['change'])); print('      full gap',P2(r['full']['gap']),'wrong passes',r['full']['wp'],'wrong fails',r['full']['wf'],'| additions gap',P2(r['additions']['gap']),r['additions']['wp'],r['additions']['wf'])
    return o
tx=lambda a:a if isinstance(a,str) else a.get('long',a.get('text'))
json.dump({s:go(s,d,tx,None) for s,d in (('study6_rerun','length_v1'),('study1_rerun','confirm_v1'),('study2_rerun','length_v1'))},open('markdown.json','w'),indent=1)
