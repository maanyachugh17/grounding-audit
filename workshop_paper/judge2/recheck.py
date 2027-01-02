"""Recomputes the main Gemma results without analyse.py, from the scores and the ratings files' own model columns."""
import csv,json,os,collections; W=os.environ['W']; G=os.environ['G']; S={(z['set'],z['row']):z for z in json.load(open('scores.json'))}
def rd(f): return list(csv.DictReader(open(W+'/'+f)))
for s,f,n,a in (('study1','study1_rerun/ratings.csv',312,'winner'),('study2','study2_rerun/ratings.csv',432,'winner')):
    R=rd(f)
    for m in ('base',a):
        x=[r for r in R if m in r['models'].split('|')]; assert len(x)==n,(m,len(x)); z=[S[s,r['row']] for r in x]
        print(s,m,'mean',round(sum(q['score'] for q in z)/n,4),'passes',sum(q['mean']>=4 for q in z),'rated',sum(r['final']=='1' for r in x),'agree',sum((q['mean']>=4)==(r['final']=='1') for q,r in zip(z,x)))
R=rd('study1_rerun/ratings.csv'); c3={(z['id'],z['model']):z['checker_v3'] for z in json.load(open(W+'/study1_rerun/scores.json'))}
w=[r for r in R if 'winner' in r['models'].split('|') and r['final']=='0' and c3[r['id'],'winner']==1]; print('checker wrongly passed',len(w),'of which Gemma passes',sum(S['study1',r['row']]['mean']>=4 for r in w))
for r in R:
    if 'Henry James' in r['answer'] and 'Stranger' in r['answer']: print(r['models'],r['final'],round(S['study1',r['row']]['score'],4),r['answer'][:150])
v=[z['mean'] for z in S.values()]; print('ratings near the threshold, 3 to 4.5:',sum(3<=q<4.5 for q in v),'of',len(v),'| above 4.5',sum(q>=4.5 for q in v),'below 2',sum(q<2 for q in v))
