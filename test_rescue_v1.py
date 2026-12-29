import csv
from types import SimpleNamespace
import pytest,torch
import rescue_v1 as r

class Fake:
    def __init__(self,seq):
        self.seq=iter(seq)
        self.history=[]
    def __call__(self,input_ids,**kw):
        self.history+=input_ids[0].tolist()
        return SimpleNamespace(logits=torch.tensor([[next(self.seq)]],dtype=torch.float32),past_key_values=True)

def test_override():
    a=Fake([[5,2,10,8],[4,7,1,0]])
    b=Fake([[1,9,2,3],[1,0,3,9]])
    x=r.decode(a,dict(input_ids=torch.tensor([[1]]),attention_mask=torch.ones(1,1,dtype=torch.long)),b,eos=(2,3))
    assert x==[dict(ids=[0],end=3,forced_stop=1,forced_continue=1)]
    assert a.history==b.history==[1,0]

def test_pad_penalty():
    s,_=r.step(Fake([[11,-1,4,6]]),torch.tensor([[0,1,2,2]]),torch.tensor([[0,1,1,1]]),None)
    assert s.tolist()[0]==pytest.approx([11,-1.1,4/1.1,6])

def test_cap_and_stop():
    enc=dict(input_ids=torch.tensor([[0]]),attention_mask=torch.tensor([[1]]))
    for i in (0,2,3):
        row=r.decode(Fake([[float(j==i) for j in range(4)]]),enc,cap=1,eos=(2,3))[0]
        assert row['ids']==([0] if not i else [])
        assert row['end']==(i or None)
    with pytest.raises(ValueError):
        r.validate(dict(ids=[1]),dict(ids=[2]))

def test_cached_batch():
    from transformers import Qwen2Config,Qwen2ForCausalLM
    torch.manual_seed(42)
    m=Qwen2ForCausalLM(Qwen2Config(vocab_size=32,hidden_size=16,intermediate_size=32,
        num_hidden_layers=1,num_attention_heads=2,num_key_value_heads=1)).eval()
    m.set_attn_implementation('eager')
    ids=torch.tensor([[0,1,2],[3,4,5]])
    mask=(ids!=0).long()
    enc=dict(input_ids=ids,attention_mask=mask)
    a=r.decode(m,enc,cap=6,eos=(30,31))
    assert a==r.decode(m,enc,m,cap=6,eos=(30,31))
    for row,t in zip(a,[[1,2],[3,4,5]]):
        expected=[]
        for _ in range(6):
            x=m(torch.tensor([t+expected]),use_cache=False).logits[0,-1].detach()
            for j in set(t+expected):
                x[j]=x[j]*1.1 if x[j]<0 else x[j]/1.1
            k=int(x.argmax())
            if k in (30,31):break
            expected.append(k)
        assert expected==row['ids']

def test_review_and_recovery(tmp_path,monkeypatch):
    monkeypatch.setattr(r,'RUN',tmp_path)
    ex=[dict(question='Q'+str(i),context='C',fact_id=str(i),condition='supporting') for i in range(4)]
    raw={m:[dict(text=c,ids=[1],end=2,forced_stop=0,forced_continue=0) for c in seq]
         for m,seq in zip(r.ARMS,['YYYY','NNYY','YNYY'])}
    r.export(ex,raw,'h')
    def fill(src,dst,flip=False):
        with (tmp_path/src).open(encoding='utf-8-sig',newline='') as f:
            rows=list(csv.reader(f))
        assert rows[0]==['n','question','context','answer','ok']
        for row in rows[1:]:
            row[-1]=str(int((row[-2]=='Y') ^ (flip and row[0]=='0')))
        with (tmp_path/dst).open('w',newline='',encoding='utf-8-sig') as f:
            csv.writer(f).writerows(rows)
        return len(rows)-1
    assert fill('review.csv','review_a.csv')==6
    fill('review.csv','review_b.csv',True)
    r.review('compare',ex,'h')
    assert fill('tiebreak.csv','tiebreak.csv')==1
    with pytest.raises(FileNotFoundError):
        r.review('score',ex,'h')
    r.review('lock',ex,'h')
    r.review('score',ex,'h')
    out=r.read(tmp_path/'results.json')['results']
    assert out['recovery_fraction']==.5 and out['recovered_losses']==1
    assert out['rescue_minus_edit']['effect']==.25
    with pytest.raises(FileExistsError):
        r.review('score',ex,'h')
    fill('review.csv','review_b.csv')
    with pytest.raises(ValueError):
        r.review('score',ex,'h')
