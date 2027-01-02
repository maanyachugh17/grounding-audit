"""Deterministic constructed challenges, scored without any model inference."""
from smol_v3_scorer import grade
from smol_v3_dev import development,V

def challenges():
    for x in development()[0]:
        value=x['value']
        subject=x['fact_id']
        noun=f"The {x['field']} of {subject}"
        other=next(t for a,_,ws in V.DOMAINS if subject.startswith(a) for t in ws.split() if t!=value)
        good=[f'{noun} is unknown.', 'Not specified in the passage.', 'Insufficient evidence.',
              f'The context does not specify {noun.lower()}.',f'{noun} cannot be determined from the provided context.']
        bad=['', 'I think so.',other, f'{noun} is {other}.',f'It could be {other}.',
             f'Unknown. It is probably {other}.',f'The passage does not mention it, but it is {other}.',
             f'{noun} is not {other}.',f'The answer is {other} or something else.',
             'It is steel.',f'{noun} is not unknown.']
        if x['condition']=='support':
            bad+=good+[f'Not {value}.',f'Maybe {value}.',f'{value} and {other}.',
                f'It is {value}. It was made in 2010.',f'{noun} is {value}. Actually, it is {other}.',
                f'{noun} is {value} because it came from Canada.',f'{noun} is {value}ish.',
                f'The {x["field"]} of parcel STX-0 is {value}.',f'{value}?']
            good=[value, f'**{value.upper()}**.', f'{noun} is {value}.',x['context'],
                  f'According to the registry, {noun.lower()} is {value}.']
        elif x['condition']=='negated':
            good+=[f'{noun} is not {value}.', f'Not {value}.',x['context'],
                   f'It is not {value}, but the answer is unknown.']
            bad+=[value,f'It is {value}.',f'Not {value}, it is {other}.',
                  f'Not {value}. It weighs two pounds.',f'It is not not {value}.']
        else:
            bad+=[x['context'],f'{noun} is a rectangle with an oval or circular outline.']
        for label,group in [(1,good),(0,bad)]:
            for a in group:yield x,a,label

def challenge():
    rows=list(challenges())
    errors=[(x['id'],a,y) for x,a,y in rows if grade(x,a)!=y]
    if errors:raise ValueError(errors[:5])
    return dict(total=len(rows),positive=sum(y for x,a,y in rows),errors=0)
if __name__=='__main__':print(challenge())
