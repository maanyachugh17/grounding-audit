import csv,pytest
import controls_v1 as c
class Tok:
    def decode(self,x,**kw):return ''.join(x)

@pytest.mark.parametrize('s,first',[('Hello. Bye!',6),('Mr. Smith left. Next',15),
 ('It is 3.1. Next',10),('No ending',9),('',0),('**Fine.** Next',9)])
def test_cuts(s,first):
    b=c.cuts(Tok(),list(s))
    assert b[0]==first and b[-1]==len(s) and c.sentence(b,128)==len(s)

def test_bias():
    assert [c.bias_cut([2,1,0],x) for x in (0,.5,1,1.1,3)]==[3,2,2,1,0]
    assert c.bias_cut([],10)==0

def test_fit():
    f=c.calibrate([('supporting',[3,2,1],[1,2,3],2)]*126)
    assert f==dict(bias=1.05,minimum=2,dev_gap_bias=0,dev_gap_sentence=0)

def test_sealed(tmp_path,monkeypatch):
    monkeypatch.setattr(c,'RUN',tmp_path)
    for v in c.MODELS:c.write(tmp_path/(v+'.seal.json'),{})
    ex=[dict(question='Q',context='C',fact_id=i,condition='supporting') for i in range(24)]
    row={k:dict(text='yes' if k=='rescue' else 'no',tokens=4) for k in c.ARMS}
    data={v:dict(fit={},rows=[row]*24) for v in c.MODELS}
    def do(cmd):c.review(cmd,ex,'test',data)
    do('export')
    with pytest.raises(FileExistsError):do('export')
    def rate(src,dst,flip=False):
        with (tmp_path/src).open(encoding='utf-8-sig',newline='') as f:h,*rows=csv.reader(f)
        for x in rows:x[-1]=str(int((x[3]=='yes')^(flip and x[0]=='0')))
        with (tmp_path/dst).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([h]+rows)
        return len(rows)
    assert rate('review.csv','review_a.csv')==48
    rate('review.csv','review_b.csv',True)
    do('compare')
    assert rate('tiebreak.csv','tiebreak.csv')==1
    with pytest.raises(FileNotFoundError):do('score')
    do('lock')
    do('score')
    assert c.read(tmp_path/'results.json')['results']['all_comparable_and_superior']
    with pytest.raises(FileExistsError):do('score')
    rate('review.csv','review_a.csv',True)
    with pytest.raises(ValueError):do('score')
