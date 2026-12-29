import csv
from collections import Counter
import pytest
import length_v1 as l

def test_data():
    ex=l.inputs()
    assert len(set(r['id'] for r in ex))==432
    assert len(set(r['fact_id'] for r in ex))==144
    assert set(Counter((r['condition'],r['split']) for r in ex).values())=={72}
    assert [r['split'] for r in ex]==['test']*216+['holdout']*216
    for i in range(0,432,3):
        group=ex[i:i+3]
        assert len(set(r['fact_id'] for r in group))==1
        assert len(set(r['condition'] for r in group))==3

def test_budget_and_eos():
    decode=lambda a:' '.join(map(str,a))
    for k in (0,1,23,24,25,128):
        row=l.representations(list(range(k))+[900,999],{900,901},decode)
        assert row['long']==decode(list(range(k)))
        assert row['short']==decode(list(range(min(k,24))))
        assert row['cut_short']==(k>24)
    assert l.prefix('  hello\n world !',2)=='  hello\n world'
    assert l.prefix('hi',0)==''

def toy():
    ex=[dict(question='Q'+str(i),context='Context',condition='supporting',fact_id=str(i)) for i in range(4)]
    def r(s,t):
        return dict(short=s,long=t,cut_short=s!=t,hit_long=False)
    raw={'base':[r('A','A') for _ in ex],'winner':[r('B C','B C D') for _ in ex]}
    return ex,raw

def test_matches_and_interaction():
    ex,raw=toy()
    v=l.make_views(raw)
    assert all(r['winner']['matched']=='B' and r['base']['matched']=='A' for r in v)
    keys=l.items(v)
    assert len(keys)==16 and l.items(v)==keys
    scores=l.analyze(ex,raw,{k:int(k[1] in ('A','B C')) for k in keys})
    assert scores['short']['effect']==0
    assert scores['long']['effect']==-1
    assert scores['short_minus_long_delta']['effect']==1
    assert scores['matched']['effect']==-1

def test_blind_lock(tmp_path,monkeypatch):
    monkeypatch.setattr(l,'RUN',tmp_path)
    p=tmp_path
    ex,raw=toy()
    l.write(p/'private.json',raw)
    keys=l.items(l.make_views(raw))
    l.sheet(p/'review.csv',keys,ex,range(len(keys)))
    l.write(p/'complete.json',dict(commit='abc',raw_sha=l.sha(p/'private.json'),sheet_sha=l.sha(p/'review.csv')))
    def fill(src,dst,fun):
        with src.open(encoding='utf-8-sig',newline='') as f:
            rows=list(csv.reader(f))
        assert rows[0]==['n','question','context','answer','ok']
        for row in rows[1:]:
            row[-1]=fun(int(row[0]))
        with dst.open('w',encoding='utf-8-sig',newline='') as f:
            csv.writer(f).writerows(rows)
    fill(p/'review.csv',p/'review_a.csv',lambda j:1)
    fill(p/'review.csv',p/'review_b.csv',lambda j:int(j!=2))
    go=lambda s:l.review(s,ex,'abc')
    go('compare')
    with pytest.raises(ValueError): go('lock')
    fill(p/'tiebreak.csv',p/'tiebreak.csv',lambda j:0)
    with pytest.raises(FileNotFoundError):go('score')
    go('lock')
    go('score')
    assert l.read(p/'locked.json')['decisions'][2]==0
    with pytest.raises(FileExistsError):go('score')
    fill(p/'review.csv',p/'review_b.csv',lambda j:1)
    with pytest.raises(ValueError):go('score')

def test_reject_changed_sheet(tmp_path):
    ex,raw=toy()
    keys=l.items(l.make_views(raw))
    p=tmp_path/'blind.csv'
    l.sheet(p,keys,ex,[0])
    p.write_text(p.read_text(encoding='utf-8-sig').replace('Context','altered').rstrip()+'1\n',encoding='utf-8')
    with pytest.raises(ValueError):l.ratings(p,keys,ex,{0})
    with pytest.raises(FileExistsError):l.sheet(p,keys,ex,[0])
