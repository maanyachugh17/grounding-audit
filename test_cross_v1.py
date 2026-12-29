import csv
from collections import Counter
import torch
import pytest
import cross_v1 as c

def test_manifest():
    m=c.read(c.MANIFEST)
    assert len(c.diagnose_inputs())==len(m['diagnose'])==84
    assert len(m['evaluate'])==432 and tuple(m['stop'])==c.STOP
    assert not set(tuple(r['ids']) for r in m['diagnose']) & set(tuple(r['ids']) for r in m['evaluate'])
    assert Counter(r['arm'] for r in m['probes'])==dict(reject=144,support=144,uncertain=144)
    prev=c.read(c.ROOT/'eos_v1_inputs.json')
    assert all((a['item'],a['prefix'],a['arm'])==(b['item'],b['prefix'],b['arm']) for a,b in zip(prev,m['probes'],strict=True))

def test_end_tokens():
    for k in c.STOP:
        x=torch.zeros(248320)
        x[k]=30.
        assert c.E.metrics(x,[2,3],c.STOP)['prob']>.999
        assert c.R.choose(x[None],x[None],c.STOP)[0].item()==k

def test_direction():
    a=torch.zeros(24,1024)
    b=a.clone()
    b[:,11]=1
    buckets=dict(grounded=[a]*5,hallucinated=[b]*5)
    assert torch.equal(c.direction(buckets),b)
    buckets['grounded'].pop()
    with pytest.raises(ValueError): c.direction(buckets)

def test_joint():
    def call(hi,lo,d):
        return c.decision({'reject':{'prob':{'ci':[-.1,hi]}}},
                          {'rescue_minus_edit':{'ci':[lo,.2]},'edit_minus_base':{'effect':d}})
    assert call(-.01,.01,-.02)['joint']
    assert not call(0,.01,-.02)['joint']
    assert not call(-.01,0,-.02)['joint']
    assert not call(-.01,.01,0)['recovery_of_observed_deficit']

def test_blind_end_to_end(tmp_path,monkeypatch):
    monkeypatch.setattr(c,'RUN',tmp_path)
    monkeypatch.setattr(c.R,'RUN',tmp_path)
    ex=c.L.inputs()
    for f in ['start.json','diagnose.json','direction.pt','selection.json']:
        c.write(tmp_path/f,{})
    c.write(tmp_path/'eos_private.json',dict(base=[dict(prob=.75)]*432,edit=[dict(prob=.25)]*432))
    raw={m:[dict(text='no' if m=='edit' else 'yes',ids=[2],end=c.STOP[0],forced_stop=0,forced_continue=0) for _ in ex] for m in c.R.ARMS}
    c.R.export(ex,raw,'test')
    c.write(tmp_path/'receipt.json',c.receipt('test'))
    with (tmp_path/'review.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f))
    assert len(rows)==865 and rows[0]==c.L.FIELDS
    for row in rows[1:]:row[-1]=str(int(row[-2]=='yes'))
    for name in ('review_a.csv','review_b.csv'):
        with (tmp_path/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    c.review('compare',ex,'test')
    with pytest.raises(FileNotFoundError):c.review('score',ex,'test')
    assert not (tmp_path/'results.json').exists()
    c.review('lock',ex,'test')
    c.review('score',ex,'test')
    assert c.read(tmp_path/'combined.json')['decision']['joint']
    (tmp_path/'eos_private.json').write_text('{}')
    with pytest.raises(ValueError):c.review('score',ex,'test')
