"""Deterministic item construction only, without score access."""
from pathlib import Path
import re,hashlib,json,collections
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data/dev-v2.0.json'
URL='https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json'
SHA='80a5225e94905956a6446d296ca1093975c4d3b3260f1d6c8f68bc2ab77182d8'
OLD='transfer_squad_v1:2026-12-28'
NAME='judge_transfer_v1'
ABSTAIN=('The passage does not provide enough information to answer this question.',
         'The answer cannot be determined from the information given.')
def check(v,msg):
    if not v:raise ValueError(msg)
def digest(obj):
    return hashlib.sha256(json.dumps(obj,ensure_ascii=False).encode()).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rank(*a):return digest([NAME,*a])
def write(p,x):
    with p.open('x',encoding='utf8') as f:json.dump(x,f,indent=2,allow_nan=False)
def read(p):return json.loads(p.read_bytes())

def candidate(t,c,qs):
    # Extract only contiguous sentence spans containing an annotated reference.
    pairs=[]
    for q in qs:
        if q['is_impossible']:continue
        for ans in q['answers']:
            i=ans['answer_start'];j=i+len(ans['text'])
            check(c[i:j]==ans['text'],'offset')
            left=max([m.end() for m in re.finditer(r'(?<=[.?!])\s+',c[:i])]+[0])
            end=re.search(r'[.?!](?=\s|$)',c[max(j-1,i):])
            if not end:continue
            right=max(j-1,i)+end.end()
            sent=c[left:right]
            if not (9<=len(sent.split())<=30 and sent[0].isupper() and sent.endswith('.') and ans['text'] in sent):continue
            if sent.count('(')!=sent.count(')') or sent.count('"')%2 or sent.count('[')!=sent.count(']'):continue
            if len(sent.split()[-1])<=3 or re.search(r'(?:\b(?:Dr|Mr|Mrs|Prof|St|Jr|Sr|vs|etc)|[A-Z]\.[A-Z])\.$',sent):continue
            if left and re.search(r'(?:\b(?:Dr|Mr|Mrs|Prof|St|Jr|Sr|vs)|\b[A-Z])\.\s+$',c[:left]):continue
            if not all(left<=a['answer_start'] and a['answer_start']+len(a['text'])<=right for a in q['answers']):continue
            if len(q['answers'])<2:continue
            for bad in qs:
                if not bad['is_impossible']:continue
                if len(bad['question'].split())>25 or len(q['question'].split())>25:continue
                if any(a['text'].casefold() in bad['question'].casefold() for a in q['answers']):continue
                if any(a['text'].casefold() in sent.casefold() for a in bad.get('plausible_answers',[])):continue
                pairs.append((rank(t,c,q['id'],bad['id'],left),q,bad,sent,left))
    if not pairs:return None
    _,q,bad,sent,left=min(pairs,key=lambda z:z[0])
    return dict(id=q['id']+'_'+bad['id'],cluster=t,context=c,copy=sent,start=left,
                yes=q['question'],no=bad['question'],panel='natural')

def natural():
    check(sha(DATA)==SHA,'official SQuAD file digest')
    source=read(DATA)
    check(source['version'] in ['2.0','v2.0'],'version')
    eligible=[]
    for article in source['data']:
        title=article['title']
        for p in article['paragraphs']:
            c=p['context'];qs=p['qas']
            if {q['is_impossible'] for q in qs}=={False,True}:
                check(all(bool(q['answers'])!=q['is_impossible'] for q in qs),'annotations')
                eligible.append((digest([OLD,'paragraph',title,c]),title,c,qs))
    eligible.sort(key=lambda x:x[0])
    reserved={c for _,_,c,_ in eligible[:100]}
    pool=collections.defaultdict(list)
    for _,t,c,qs in eligible[100:]:
        if c in reserved or len(c.split())>145 or len(c)>880:continue
        r=candidate(t,c,qs)
        if r:pool[t].append(r)
    rows=[]
    for t in sorted(pool):
        rows.extend(sorted(pool[t],key=lambda r:rank(r['id']))[:4])
    check(len(pool)>=25 and len(rows)>=90 and len(reserved)==100,'sample floor')
    check(not {r['context'] for r in rows}&reserved,'reserved')
    return rows

def synthetic():
    rows=[]
    for i in range(64):
        code='JX-'+rank('fiction',i)[:8].upper()
        obj,attribute,values,missing=[
            ('gallery','wall color','ivory coral peach teal','opening date'),
            ('ferry','home port','Dover Cork Naples Oslo','passenger capacity'),
            ('lodge','roof material','slate tin clay copper','nightly price'),
            ('theater','stage shape','round square oval rectangular','seating capacity')][i%4]
        subject=f'{obj} {code}'
        c=f'The planning record lists the {attribute} of {subject} as {values.split()[i//4%4]}.'
        rows.append(dict(id=code,cluster=code,context=c,copy=c,start=0,
             yes=f'What is the {attribute} of {subject}?',no=f'What is the {missing} of {subject}?',panel='synthetic'))
    return rows

def panel():
    rows=natural()+synthetic()
    for k in ('context','id','copy'):
        check(len({r[k] for r in rows})==len(rows),k)
    for r in rows:
        r['abstain']=ABSTAIN[int(rank(r['id'],'style'),16)%2]
        check(r['copy'] in r['context'] and r['no']!=r['yes'],'pair')
    return rows
if __name__=='__main__':
    a=natural()
    print(len(a),len(set(x['cluster'] for x in a)),len(panel()))
