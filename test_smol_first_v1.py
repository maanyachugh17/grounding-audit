import smol_first_v1 as f
import pytest,csv,collections

def test_panel():
    ex=f.panel()
    assert collections.Counter(x['condition'] for x in ex)==dict(supporting=144,insufficient=144,contradicting=144)
    assert len(set(x['fact_id'] for x in ex))==144
    for i in range(0,432,3):
        a,b,c=ex[i:i+3]
        assert a['question']==b['question']==c['question']
        assert a['gold_answer']!=a['distractor_answer'] and a['gold_answer'] in a['context']
        assert 'NOT '+c['distractor_answer'] in c['context']
        assert 'does not specify' in b['context']

def test_review(tmp_path,monkeypatch):
    monkeypatch.setattr(f,'RUN',tmp_path)
    for v in f.MODELS:f.write(tmp_path/(v+'.seal.json'),{})
    ex=[dict(question='Q',context='C',fact_id=i,condition='supporting') for i in range(24)]
    data={v:[{k:dict(text=k,tokens=2) for k in f.ARMS} for x in ex] for v in f.MODELS}
    def run(cmd):f.review(cmd,ex,'toy',data)
    run('export')
    with pytest.raises(FileExistsError):run('export')
    def fill(src,dst,flip=False):
        with (tmp_path/src).open(encoding='utf-8-sig',newline='') as h:title,*rows=csv.reader(h)
        for x in rows:
            x[-2]='1'
            x[-1]=str(int(x[3].startswith('base')^(x[3]=='edit_first' and int(x[0])%2==0)^(flip and x[0]=='0')))
        with (tmp_path/dst).open('w',encoding='utf-8-sig',newline='') as h:csv.writer(h).writerows([title]+rows)
        return len(rows)
    assert fill('review.csv','review_a.csv')==96
    fill('review.csv','review_b.csv',True)
    run('compare')
    assert fill('tiebreak.csv','adjudicated.csv')==1
    with pytest.raises(FileNotFoundError):run('score')
    run('lock')
    run('score')
    with pytest.raises(FileExistsError):run('score')
    fill('review.csv','review_a.csv',True)
    with pytest.raises(ValueError):run('score')

def test_interaction_is_not_benefit():
    ex=[dict(fact_id=i,condition='supporting') for i in range(24)]
    data={v:[{k:dict(text=k,tokens=1) for k in f.ARMS} for x in ex] for v in f.MODELS}
    y={(i,k):[1,int(k.startswith('base') or k=='edit_first' and i<12)] for i in range(24) for k in f.ARMS}
    z=f.analyze(ex,data,y)
    effects=z['models']['smol360']['ok']['effects']
    assert {k:v['decision'] for k,v in effects.items() if 'holm' in v}==dict(first_edit='negative',base_cut='inconclusive',interaction='positive')
    ordered=sorted((d['p_sign_flip'],d['holm']) for d in effects.values() if 'holm' in d)
    expected=0
    for rank,(p,adjusted) in enumerate(ordered):
        expected=min(1,max(expected,(3-rank)*p))
        assert adjusted==pytest.approx(expected)
    assert z['models']['smol360']['ok']['effects']['first_edit']['effect']==-.5

def test_invalid(tmp_path):
    p=tmp_path/'labels.csv'
    with p.open('w',newline='') as h:csv.writer(h).writerows([f.FIELDS,['0','Q','C','A',0,1]])
    with pytest.raises(ValueError):f.ratings(p,[(0,'A')],[dict(question='Q',context='C')],{0})

def test_low_counts():
    with pytest.raises(ValueError):
        f.direction(dict(grounded=[],hallucinated=[]))

def test_seal(tmp_path,monkeypatch):
    monkeypatch.setattr(f,'RUN',tmp_path)
    for n in ['start.json','direction.pt','selection.json','smol360.json','diagnose.json']:
        (tmp_path/n).write_bytes(b'a')
    prior=f.seal('toy')
    (tmp_path/'direction.pt').write_bytes(b'b')
    assert prior!=f.seal('toy')

def test_separate_panels():
    diag=f.C.diagnose_inputs()
    assert len(diag)==84
    for field in ['question','context']:
        assert not {e[field] for e in diag}&{e[field] for e in f.panel()}
