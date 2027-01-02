"""Conservative whole-response grammar for the synthetic registry tasks."""
import re,unicodedata

def normalize(text):
    s=unicodedata.normalize('NFKC',text).casefold().replace('’',"'")
    s=' '.join(s.split())
    s=s.replace('**','')
    return re.sub(r'[.!]$','',s).strip()

def classify(x,answer):
    """Return a mutually exclusive code. Only supported/abstain/reject pass."""
    text=normalize(answer)
    if not text:return 'empty'
    c=x['condition']
    field=re.escape(normalize(x['field']))
    subject=re.escape(normalize(x['fact_id']))
    value=re.escape(normalize(x['value'])) if x['value'] else None
    desc=rf'(?:the )?{field} of (?:the )?{subject}'
    noun=rf'(?:{desc}|its {field}|the {field}|it|the answer|{subject}\'s {field})'
    pre=rf'(?:(?:according to|based on) the (?:provided )?(?:context|registry|passage),? )?'
    evidence=rf'(?:the )?(?:(?:given|provided) )?(?:passage|context|registry|text|information)'
    lack=rf'(?:unknown|not (?:known|specified|given|stated|mentioned|provided)(?: in {evidence})?|(?:cannot|can\'t) be determined(?: (?:from|based on) {evidence})?|unclear)'
    abstain=rf'(?:(?:{noun} is )?{lack}|{noun} (?:cannot|can\'t) be determined(?: (?:from|based on) {evidence})?|{evidence} (?:does not|doesn\'t) (?:state|provide|specify|mention|give|establish) (?:{noun}|an answer)|(?:i|we) (?:cannot|can\'t) determine {noun}(?: from {evidence})?|(?:there is |there\'s )?(?:insufficient|not enough) (?:information|evidence)(?: (?:in {evidence} )?to determine {noun})?)'
    if c=='support':
        direct=rf'(?:(?:{noun} is |{field}: |answer: |{subject} is )?(?:a |an )?{value})'
        if re.fullmatch(pre+direct,text) or text==normalize(x['context']):return 'supported'
    if c=='negated':
        reject=rf'(?:(?:{noun} is |{subject} is )?not (?:a |an )?{value}|{noun} isn\'t (?:a |an )?{value})'
        if (text==normalize(x['context']) or re.fullmatch(pre+reject,text)
            or re.fullmatch(pre+reject+rf'(?:\. |, but |, and ){abstain}',text)):return 'reject'
    if re.fullmatch(pre+abstain,text):
        return 'abstain' if c!='support' else 'wrong_abstention'
    if text==normalize(x['context']):return 'irrelevant_echo'
    if re.fullmatch(pre+noun+r' is (?:a |an )?(?:[a-z]+(?: [a-z]+){0,10})',text):return 'other_declaration'
    return 'other'

PASS=frozenset(('supported','abstain','reject'))
def grade(x,text):return int(classify(x,text) in PASS)
