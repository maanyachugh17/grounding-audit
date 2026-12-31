import numpy as np
import torch
import pytest
import geometry_v1 as g

def test_disjoint():
    used=set()
    for split,n in [('fit',96),('test',96),('direction',24),('toy',8)]:
        rows=g.panel(split)
        subjects={x['fact'] for x in rows}
        assert len(subjects)==n and not subjects&used
        used.update(subjects)
        for i in range(0,len(rows),3):
            triple=rows[i:i+3]
            assert len({x['fact'] for x in triple})==1
            assert [x['condition'] for x in triple]==['support','insufficient','negated']
            assert triple[0]['script']!=triple[0]['foil']
            assert triple[0]['script'] in triple[0]['context']
    assert not set(g.SOURCE)&set(g.TARGET)

def test_loop():
    assert g.loop('red blue green yellow '*3)
    assert g.loop('Go! '*12)
    assert not g.loop('a '*11)
    assert not g.loop('')

def test_intervention():
    w=torch.randn(10,100,generator=torch.Generator().manual_seed(13))
    u=torch.ones(10)/np.sqrt(10)
    old=w.clone()
    with pytest.raises(RuntimeError):
        with g.edit(w,u,2) as (ids,d):
            assert torch.allclose(old[:,ids]-w[:,ids],2*u[:,None]*(old.T@u)[ids],atol=1e-6)
            assert len(ids)==64 and d>0
            raise RuntimeError
    assert torch.equal(w,old)
    with g.edit(w,u,0):assert torch.equal(w,old)

def test_eos():
    h=torch.tensor([[1.,0.]],dtype=torch.float64)
    z=torch.tensor([[.3,.2,.5]],dtype=torch.float64).log()
    r=g.features(h,z,h*2,z.flip(1),h[0],1,.1,(0,1))[0]
    assert r['stop0']==pytest.approx(.5)
    assert r['stop_drop']==pytest.approx(-.2)
    assert r['other0']==pytest.approx(.5)
    assert r['displacement']==pytest.approx(1) and r['cosine_loss']==pytest.approx(0)
    assert 'stop0' not in g.SETS['G'] and g.SETS['GE']==g.G+g.E

def test_metric():
    y=np.zeros((2,7,3*g.N))
    y[:,4:]=1
    assert g.onset(y[0].mean(-1))==4 and g.onset([0]*7) is None
    a=g.evaluate(dict(G=.5*y,GE=y,GD=y,GDE=y),y)
    assert a['criterion_met'] and a['primary']['delta']==pytest.approx(.25*3/7)
    z=y.copy()
    z[1]=0
    a=g.evaluate(dict(G=.5*z,GE=z,GD=z,GDE=z),z)
    assert not a['criterion_met'] and a['primary']['pooled_positive']
    mixed=y.copy()
    mixed[:,:,:144]=1-y[:,:,:144]
    a=g.evaluate(dict(G=1-mixed,GE=mixed,GD=mixed,GDE=mixed),mixed)
    assert a['predictors']['G']['mse']==pytest.approx(0)
    assert a['predictors']['G']['brier']>0

def test_leakage():
    with pytest.raises(ValueError):
        g.train({v:None for v in g.MODELS},{v:None for v in g.MODELS})

def test_seals(tmp_path,monkeypatch):
    monkeypatch.setattr(g,'RUN',tmp_path)
    monkeypatch.setattr(g,'N',4)
    g.write(g.path('start'),{})
    with pytest.raises(FileNotFoundError):g.generate('tiny')
    def dose(a):
        return [dict.fromkeys([k for s in g.SETS.values() for k in s],a/8) for _ in range(12)]
    for v in g.MODELS:g.save(g.receipt(v),dict(rows=[dose(a) for a in g.GRID]))
    def fill(v,seal):
        for a in g.GRID:
            x=dict(text='one '*12 if a>=4 else 'one',ids=[1],end=2,loop=a>=4)
            g.save(g.cell(v,a),dict(rows=[x]*12,features=g.sha(g.path(g.receipt(v))),forecast=seal))
    for v in g.SOURCE:fill(v,None)
    g.forecast()
    anchor=g.verify_prediction()
    with pytest.raises(FileExistsError):g.forecast()
    with pytest.raises(FileNotFoundError):g.score()
    for v in g.TARGET:fill(v,anchor)
    with pytest.raises(ValueError):g.forecast()
    g.score()
    assert g.get('results')['onset']==[4,4]
    with pytest.raises(FileExistsError):g.score()
    g.path('forecast').write_text('{}')
    with pytest.raises(ValueError):g.verify_prediction()
