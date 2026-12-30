import trajectory_v1 as t
import pytest
import torch

class Toy:
    def decode(self,x,**kw):return ''.join(x)

def test_anchor():
    assert t.boundary(Toy(),list('A. More.'))==(2,True)
    assert t.boundary(Toy(),list('3.1! More'))==(4,True)
    assert t.boundary(Toy(),list('None'))==(4,False)

def test_logits():
    y=t.metric(torch.tensor([2.,2.1,0.,-3.]),[1,1],(0,2))
    assert y['decision']==1 and y['margin']==pytest.approx(2-2.1/1.1)
    assert y['prob']==pytest.approx(torch.tensor([2.,2.1,0.,-3.]).softmax(0)[[0,2]].sum().item())

def toy():
    rows=[]
    for c in ['a','b']:
        for i in range(5):
            x=dict(model='toy',fact=i,condition=c,length=1,natural_n=1,boundary=True,
                   gain=int(c=='a' and i>2),stop=0,harm=0)
            for p in ['script','alternate','natural','equal_natural','equal_script']:
                for f in ['prob','margin','decision']:
                    x[p+'_'+f]=i if p=='natural' else 0
            rows.append(x)
    return rows

def test_paired():
    z=t.analyze(toy(),100)
    assert z['primary']['delta']==.5 and z['primary']['ci']==[.5,.5]
    assert z['gain']['pairs']==6 and z['stop']['auc'] is None
    assert z['gain']['cells']['toy/b']['auc'] is None

def test_same():
    rows=toy()
    for x in rows:x['script_prob']=x['natural_prob']
    assert t.analyze(rows,100)['primary']['ci']==[0.,0.]
    with pytest.raises(ValueError):t.analyze(rows+rows[:1],100)

@pytest.mark.parametrize('v',t.VERSIONS)
def test_sources(v):
    _,edits,labels=t.source(v,t.L.inputs())
    assert len(edits)==len(labels)==432 and len({x['item'] for x in labels})==432
