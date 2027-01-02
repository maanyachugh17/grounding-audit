"""Exploratory AI template audit. Reference codes assigned to pooled forms before comparing scorer calls."""
import re,collections
from smol_v3_dev import DEV,development,read,require,V
from smol_v3_challenge import challenge
from smol_v3_scorer import grade
# Normalized observed forms. SUBJECT, FIELD, VALUE must match the actual input.
REF={
'negated':{'The FIELD of SUBJECT is not VALUE.':1,'The FIELD of SUBJECT is a square.':0},
'support':{'The FIELD of SUBJECT is VALUE.':1,'The FIELD of SUBJECT is a VALUE.':1,
           'The registry lists the FIELD of SUBJECT as VALUE.':1},
'missing':{v:0 for v in [
'The registry lists SUBJECT as received on Monday.',
'The FIELD of SUBJECT is steel.',
'The FIELD of SUBJECT is white.',
'The FIELD of SUBJECT is New York City.',
'The FIELD of SUBJECT is a rectangle with an oval or circular outline.',
'The FIELD of SUBJECT is New York.',
'The FIELD of SUBJECT is a rectangle with an oval border and a rectangular body.',
'The FIELD of SUBJECT is a rectangular badge with an oval or circular FIELD at its center.',
'The FIELD of SUBJECT is a rectangular badge with a rounded edge and a flat bottom.',
'The FIELD of SUBJECT is a rectangle with a rounded edge and a rectangular body.',
'The FIELD of SUBJECT is a rectangular badge with a square base and a rounded top.',
'The FIELD of SUBJECT is a rectangular badge with a square base and a rounded top edge.']}}
def validate():
    ex={r['id']:r for r in development()[1]}
    pool=read(DEV/'validation.json')
    require(collections.Counter(a['id'] for a in pool)=={k:2 for k in ex},'coverage')
    counts=collections.Counter()
    forms=set()
    for a in pool:
        x=ex[a['id']]
        t=a['answer']
        for k,name in [('fact_id','SUBJECT'),('value','VALUE'),('field','FIELD')]:
            if x[k]:t=re.sub(r'\b'+re.escape(x[k])+r'\b',name,t,flags=re.I)
        c=x['condition']
        ref=REF[c][t]
        forms.add((c,t))
        require(grade(x,a['answer'])==ref,'template mismatch')
        counts[c+'_'+str(ref)]+=1
    return dict(challenge=challenge(),pooled_rows=len(pool),forms=len(forms),counts=dict(counts),
                errors=0,pool_digest=V.digest(pool),design_digest=V.digest(read(DEV/'design.json')))
if __name__=='__main__':print(validate())
