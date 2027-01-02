# Follow-ups added after the planned analysis was seen.
import os,sys,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sweep192 import *
k2={r['row']:int(r['final']) for r in csv.DictReader(open(os.environ['W']+'/earlier_facts_review/ratings_192_edits.csv'))}; wy={r['row']:r['final_reason'] for r in csv.DictReader(open(os.environ['W']+'/earlier_facts_review/ratings_192_edits.csv'))}
ky={(z['id'],z['answer']):z['row'] for z in json.load(open(S+'/labkey/key192.json'))}; L2=lambda r:k2[ky[(r['id'],r['generated'].strip())]]; Y2=lambda r:wy[ky[(r['id'],r['generated'].strip())]]
if __name__=='__main__':
    O=run(L2,lambda *a:None); v=O['v']; W_=lambda n:st.mean(wd(r) for r in R0[n]); print('base words',round(st.mean(map(wd,B0)),2),'base judge',round(st.mean(r['judge_score'] for r in B0),4))
    for lab_,o in (('judge top 6',sorted(names,key=lambda n:-v['judge'][n])[:6]),('rated worst 6',sorted(names,key=lambda n:v['rated'][n])[:6]),('rated best 6',sorted(names,key=lambda n:-v['rated'][n])[:6])):
        print(lab_); [print('  ',n,'judge x100',round(100*v['judge'][n]/96,2),'judge rank',1+sum(v['judge'][m]>v['judge'][n] for m in names),'rated net',v['rated'][n],'v2',v['v2'][n],'v3',v['v3'][n],'words',round(W_(n),1),'changed',O['changed'][n]) for n in o]
    print('edits with mean words >= 1.5x base',sum(W_(n)>=1.5*st.mean(map(wd,B0)) for n in names),[(n,round(W_(n),1),v['rated'][n]) for n in names if W_(n)>=1.5*st.mean(map(wd,B0))])
    w='L23_a8_k64'; print('winner by type',{c:(sum(L2(r) for r in B0 if r['condition']==c),sum(L2(r) for r in R0[w] if r['condition']==c),round(100*st.mean(a['judge_score']-b['judge_score'] for a,b in zip(R0[w],B0) if b['condition']==c),1)) for c in T}); print('spearman judge v rated without the winner',round(sp([v['judge'][n] for n in names if n!=w],[v['rated'][n] for n in names if n!=w]),3))
    print('either rater alone: net of winner same rows disagree only s0041,s0138')
