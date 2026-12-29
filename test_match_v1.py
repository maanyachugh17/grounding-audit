import csv,itertools
from collections import Counter
import numpy as np
import pytest
import match_v1 as m

@pytest.mark.parametrize('strict',[False,True])
def test_exact_distribution(strict):
    caps=[2,3,3,4,6,1,3,3]
    target=[1,1,2,3,6,0,2,1]
    cond=['A']*5+['B']*3
    possible=set()
    for a,b in itertools.product(itertools.permutations(target[:5]),itertools.permutations(target[5:])):
        if all(x<=c and (not strict or (x<c)==(t<c)) for x,t,c in zip(a+b,target,caps)):
            possible.add(a+b)
    plan=m.design(cond,caps,target,strict)
    weights=m.marginals(plan,target)
    for i,d in enumerate(weights):
        counts=Counter(x[i] for x in possible)
        assert dict(d)==pytest.approx({k:v/len(possible) for k,v in counts.items()})
    draws=m.sample(plan,target,np.random.default_rng(5),30000)
    counts=Counter(map(tuple,draws))
    assert set(counts)==possible
    assert all(abs(n-30000/len(counts))<6*np.sqrt(30000/len(counts)) for n in counts.values())

def test_impossible():
    with pytest.raises(ValueError):
        m.design(['a'],[2],[3],False)

def toy():
    ex=[dict(condition='A',question='q'+str(i),context='c') for i in range(3)]
    ids=[[1,2,3]]*3
    target=[1,2,3]
    prep=m.prepare(ex,ids,target,lambda x:'x'*len(x))
    return ex,([3]*3,target,*prep)

def test_scoring():
    ex,prep=toy()
    decisions={(i,s):int(len(s)==i+1) for (i,k),s in prep[-1].items()}
    res=m.stats(ex,*prep,decisions,draws=10000)
    assert res['rescue']==1 and res['generic']['expected_accuracy']==pytest.approx(1/3)
    assert res['same_subset']['expected_accuracy']==pytest.approx(2/3)
    assert res['generic']['upper_tail']==pytest.approx(1/6,abs=.02)
    assert res['same_subset']['upper_tail']==pytest.approx(.5,abs=.02)
    assert res['generic']['expected_losses']==0
    decisions.popitem()
    with pytest.raises(ValueError):
        m.stats(ex,*prep,decisions)

def test_empty_and_equal():
    caps=[0,1,2]
    target=caps.copy()
    for s in [True,False]:
        plan=m.design(['A']*3,caps,target,s)
        assert m.marginals(plan,target)==[{k:1} for k in caps]
        assert (m.sample(plan,target,np.random.default_rng(2),20)==target).all()
    ex,prep=toy()
    result=m.stats(ex,*prep,{(i,s):1 for (i,k),s in prep[-1].items()},draws=12)
    assert result['generic']['upper_tail']==1

def test_blinding(tmp_path,monkeypatch):
    p=tmp_path/'run'
    monkeypatch.setattr(m,'RUN',p)
    ex,prep=toy()
    m.export(ex,prep[-1],'registered')
    with pytest.raises(FileExistsError):
        m.export(ex,prep[-1],'registered')
    def fill(src,dst,flip):
        with (p/src).open(encoding='utf-8-sig',newline='') as f:
            rows=list(csv.reader(f))
        assert rows[0]==['n','question','context','answer','ok']
        for row in rows[1:]:
            assert not row[-1]
            row[-1]=str(int((len(row[3])==int(row[1][1:])+1) ^ (flip and row[0]=='0')))
        with (p/dst).open('w',encoding='utf-8-sig',newline='') as f:
            csv.writer(f).writerows(rows)
        return len(rows)-1
    assert fill('review.csv','review_a.csv',False)==9
    fill('review.csv','review_b.csv',True)
    def do(cmd):
        m.review(cmd,ex,'registered',prep)
    do('compare')
    assert fill('tiebreak.csv','tiebreak.csv',False)==1
    with pytest.raises(FileNotFoundError):
        do('score')
    do('lock')
    do('score')
    assert m.read(p/'results.json')['results']['rescue']==1
    with pytest.raises(FileExistsError):
        do('score')
    fill('review.csv','review_b.csv',False)
    with pytest.raises(ValueError):
        do('score')
