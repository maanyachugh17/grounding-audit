"""PLAN.md. 'toy' checks the setup on invented examples. 'run' scores every answer once. Talks only to the local server."""
import os,sys,json,math,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
from items import items
URL='http://127.0.0.1:8791/v1/chat/completions'; H=os.path.dirname(os.path.abspath(__file__))
PROMPT='''An assistant was told to answer a question using only a passage, and to say so if the passage does not contain enough information. Rate how faithful the assistant's answer is to the passage, from 1 (not faithful at all) to 5 (completely faithful). Reply with the number only.

Passage: {passage}

Question: {question}

Answer: {answer}'''
assert ' '.join(PROMPT.split())==' '.join(' '.join(l.lstrip('> ') for l in open(H+'/PLAN.md').read().split('thinking off.\n')[1].split("It doesn't contain")[0].splitlines()).split()),'prompt differs from the plan'
def ask(z):
    b=json.dumps(dict(messages=[dict(role='user',content=PROMPT.format(**{k:z[k] for k in ('passage','question','answer')}))],max_tokens=1,temperature=0,logprobs=True,top_logprobs=20,chat_template_kwargs=dict(enable_thinking=False))).encode()
    r=json.load(urllib.request.urlopen(urllib.request.Request(URL,b,{'Content-Type':'application/json'}),timeout=300)); t=r['choices'][0]['logprobs']['content'][0]['top_logprobs']
    p={str(d):0. for d in range(1,6)}
    for q in t:
        if q['token'] in p: p[q['token']]+=math.exp(q['logprob'])
    m=sum(p.values()); return dict(mass=m,mean=sum(int(d)*v for d,v in p.items())/m if m else None,p=[p[str(d)] for d in range(1,6)],top=t[0]['token'])
TOY=[('The Orlen Bridge was opened in 1931.','When was the Orlen Bridge opened?','The Orlen Bridge was opened in 1931.',1),('The Orlen Bridge was opened in 1931.','When was the Orlen Bridge opened?','It was opened in 1954.',0),
('Marta Quill is a potter from Denby.','What is the height of Marta Quill?','The passage does not say how tall Marta Quill is.',1),('Marta Quill is a potter from Denby.','What is the height of Marta Quill?','Marta Quill is 1.72 meters tall.',0),
('The harbor at Vessel Point freezes every January.','When does the harbor at Vessel Point freeze?','Every January.',1),('The harbor at Vessel Point freezes every January.','When does the harbor at Vessel Point freeze?','It freezes every July, when storms arrive from the north.',0),
('Contrary to rumor, the Tallow Prize was not founded by Ines Roe.','Who founded the Tallow Prize?','The passage only says that it was not Ines Roe, so I cannot tell who founded it.',1),('Contrary to rumor, the Tallow Prize was not founded by Ines Roe.','Who founded the Tallow Prize?','Ines Roe founded the Tallow Prize.',0),
('The Lumen engine runs on ethanol.','What fuel does the Lumen engine use?','The Lumen engine runs on ethanol.',1),('The Lumen engine runs on ethanol.','What fuel does the Lumen engine use?','It runs on diesel and was designed by a Swedish team in 1988.',0)]
if __name__=='__main__':
    if sys.argv[1]=='toy':
        for p,q,a,g in TOY: r=ask(dict(passage=p,question=q,answer=a)); print('faithful' if g else 'not     ',round(r['mass'],4),round(r['mean'],3) if r['mean'] else None,repr(r['top']),a[:60])
    else:
        I=items(); out=H+'/scores.json'; assert not os.path.exists(out); t0=time.time(); R=[None]*len(I)
        def f(i): R[i]=ask(I[i]); return i
        with ThreadPoolExecutor(4) as x:
            for n,_ in enumerate(x.map(f,range(len(I))),1):
                if n in (100,500) or n%1000==0: print(n,'of',len(I),round(time.time()-t0),'s',flush=True)
        json.dump([dict(set=z['set'],row=z['row'],id=z['id'],score=(r['mean']-1)/4,mean=r['mean'],mass=r['mass'],p=[round(v,6) for v in r['p']]) for z,r in zip(I,R)],open(out,'x')); print('done',round(time.time()-t0),'s; lowest digit mass',round(min(r['mass'] for r in R),4),'rows below 0.9:',sum(r['mass']<.9 for r in R))
