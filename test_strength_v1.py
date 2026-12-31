import csv,pytest
import strength_v1 as s
from strength_v1 import np

def test_boundaries():
    assert s.flags('The, '*12)==(True,True)
    assert not s.flags('The '*11)[0]
    assert s.flags("a b c d "*3)[0]
    assert s.flags('a b c d x a b c d y a b c d z a b c d')==(False,True)
    assert not s.flags('')[0]
    assert s.onset([0]*7) is None
    assert s.onset([.1]*7)==0
    assert s.onset([0,0,.1,.06,0,0,0])==1

def test_cap():
    assert s.record([4]*128,None,'word '*128,(0,2))['cap']
    assert not s.record([],0,'',(0,2))['cap']
    for ids,end in [([0],2),([1],None),([4]*128,2),([],3)]:
        with pytest.raises(ValueError):s.record(ids,end,'',(0,2))

def test_predictions():
    p=np.array([[.9,.9,.9,.9,.7,.1,.1],[.3]*7])
    base,e=s.forecasts(np.array([[0.,1.],[.1,.9]]),p)
    assert np.allclose(e[0],[0,0,0,0,.25,1,1])
    assert np.array_equal(base[1],e[1])
    assert s.gain(e,p)>0 and s.gain(base,p)<0
    assert s.gain(base,np.ones_like(p))==0
    assert s.gain(e[:,[0,1,2,3,4,5,6]],p)==s.gain(e,p)
    assert s.forecasts(np.array([[0.,1.]]),np.array([[.8,.95,.8,.4,.2,.1,.4]]))[1].tolist()==[[0,0,0,1,1,1,1]]

def test_transfer():
    y=np.tile(np.arange(7),(3,1)).astype(float)
    z=y.copy()
    y[0]+=2
    assert s.transfer(y,z)['mae']==[2,1,1]

def test_integrity(tmp_path,monkeypatch):
    monkeypatch.setattr(s,'RUN',tmp_path)
    s.write(tmp_path/'start.json',{})
    s.save('toy',{'x':2})
    assert s.retrieve('toy')['x']==2
    with pytest.raises(FileExistsError):s.save('toy',{})
    (tmp_path/'toy.json').write_text('{}')
    with pytest.raises(ValueError):s.retrieve('toy')

def fake():
    ex=[dict(question='toy',context='passage',condition=str(i%3),fact_id=i//3) for i in range(432)]
    data={}
    probes=[]
    for v in s.MODELS:
        data[v]={}
        doses=[]
        for a in s.GRID:
            loop=a>=4
            x=s.record([4]*12 if loop else [4],2,'go '*12 if loop else 'go',(0,2))
            data[v][a]=[x]*432
            d=[dict(prob=float(not loop))]*432
            doses.append(dict(relative=a/100,natural=d,script=d))
        probes.append(dict(doses=doses,anchors=[data[v][0],data[v][8]]))
    return ex,data,probes

def test_blinded_pipeline(tmp_path,monkeypatch):
    monkeypatch.setattr(s,'RUN',tmp_path)
    s.write(tmp_path/'start.json',{})
    ex,data,p=fake()
    for v,probe in zip(s.MODELS,p):s.save(v,probe)
    with pytest.raises(FileNotFoundError):s.verify_forecast()
    s.save('forecast',s.prediction(p))
    h=s.verify_forecast()
    for v in s.MODELS:
        for a in s.NEW:s.save(s.name(v,a),dict(forecast=h,rows=data[v][a]))
    p2,data2=s.gather()
    assert data2==data
    def run(stage):s.review(stage,ex,'toy',data2,p2)
    run('export')
    with pytest.raises(FileExistsError):run('export')
    def fill(src,dst,flip=False):
        with (tmp_path/src).open(encoding='utf-8-sig',newline='') as f:head,*rows=csv.reader(f)
        for x in rows:x[4:]=['1',str(int(bool(x[3]=='go')^(flip and x[0]=='0')))]
        with (tmp_path/dst).open('x',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([head]+rows)
        return len(rows)
    assert fill('review.csv','review_a.csv')==864
    fill('review.csv','review_b.csv',True)
    run('compare')
    assert fill('tiebreak.csv','adjudicated.csv')==1
    with pytest.raises(FileNotFoundError):run('score')
    run('lock')
    run('score')
    z=s.read(tmp_path/'results.json')['results']
    assert z['prediction']['criterion_met'] and z['prediction']['eos_mse']==0
    for model in z['models'].values():
        assert model['onset']==model['severe']==model['eos_onset']==4
        assert model['trend']['decision']=='increase'
        assert model['doses'][4]['ok']==0
        assert model['bootstrap']['first_crossing_counts']=={'4':10000}
    with pytest.raises(FileExistsError):run('lock')
    (tmp_path/'adjudicated.csv').write_text('bad')
    with pytest.raises(ValueError):run('score')
