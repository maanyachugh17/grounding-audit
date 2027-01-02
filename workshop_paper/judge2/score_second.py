"""PLAN.md: 'the second model's answers, if they are ready and labeled'. Same prompt, score and server as score.py."""
import os,json,time; from concurrent.futures import ThreadPoolExecutor
import score; from items import E
W,S=os.environ['W'],os.environ['S']; H=os.path.dirname(os.path.abspath(__file__)); K=W+'/study6_rerun/rating_key.json'; K=K if os.path.exists(K) else S+'/labkey/key_s6.json'
ex=[json.loads(l) for l in open(os.environ['G']+'/data/length_v1.jsonl')]; key=json.load(open(K)); I=[dict(set='study6',row=z['row'],id=ex[z['i']]['id'],question=ex[z['i']]['question'],passage=ex[z['i']]['context'],answer=z['answer']) for z in key]
if __name__=='__main__':
    assert not os.path.exists(H+'/scores_second.json'); t=time.time()
    with ThreadPoolExecutor(4) as x: R=list(x.map(score.ask,I))
    json.dump([dict(set=z['set'],row=z['row'],id=z['id'],score=(r['mean']-1)/4,mean=r['mean'],mass=r['mass'],p=[round(v,6) for v in r['p']]) for z,r in zip(I,R)],open(H+'/scores_second.json','x')); print('second model',len(I),round(time.time()-t),'s; lowest digit mass',round(min(r['mass'] for r in R),4))
