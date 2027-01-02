"""Study 6 once, in the order of cross_v1.generate: diagnostics, direction, zero-strength check, probes, three arms."""
from repo6 import *
import torch,json,copy,hashlib,time,runner,pipeline
from transformers import AutoModelForCausalLM,AutoTokenizer
assert not os.path.exists('answers.json'),'already run'; t0=time.time(); P=S+'/models/qwen35'; torch.set_num_threads(1)
tok=AutoTokenizer.from_pretrained(P); tok.padding_side='left'; assert (tok.eos_token_id,tok.pad_token_id)==X.STOP
m=X.manifest(tok); assert m==json.load(open(G+'/cross_v1_inputs.json')),'token inputs differ'; print('token inputs identical',flush=True)
base=AutoModelForCausalLM.from_pretrained(P,dtype=torch.float32,attn_implementation='eager').eval().to('mps'); assert runner.weights_fingerprint(base)==X.FP,'wrong weights'; print('weights fingerprint matches',round(time.time()-t0),flush=True)
X.smoke(base,tok); print('repository smoke test passed',round(time.time()-t0),flush=True)
ex=X.L.inputs(); buckets,audit=X.collect(base,tok,X.diagnose_inputs(),m['diagnose']); u=X.direction(buckets); print('direction fitted from',{k:len(v) for k,v in buckets.items()},round(time.time()-t0),flush=True)
edit=copy.deepcopy(base).eval()
with runner.edit_session(edit,[23]):
    cols=X.intervene(edit,u,0); assert runner.weights_fingerprint(edit)==X.FP; a=X.measure(base,m['probes']); assert a==X.measure(edit,m['probes']); print('strength zero changes nothing',round(time.time()-t0),flush=True)
raw={k:[] for k in R.ARMS}
with runner.edit_session(edit,[23]):
    assert cols==X.intervene(edit,u,8) and runner.weights_fingerprint(base)==X.FP!=runner.weights_fingerprint(edit); b=X.measure(edit,m['probes'])
    for i in range(0,len(ex),8):
        enc=R.encode(tok,[pipeline.build_prompt(tok,e['question'],e['context']) for e in ex[i:i+8]])
        for arm,mo,gate in [('base',base,None),('edit',edit,None),('rescue',edit,base)]:
            for row in R.decode(mo,enc,gate,eos=X.STOP): row['text']=tok.decode(row['ids'],skip_special_tokens=True); raw[arm].append(row)
        print('batch',i//8+1,'of 54',round(time.time()-t0),flush=True)
    for x,y in zip(raw['edit'],raw['rescue'],strict=True): R.validate(x,y)
assert all(runner.weights_fingerprint(z)==X.FP for z in (base,edit)); torch.save(u.cpu(),'direction.pt')
json.dump(dict(columns=cols,diagnose=audit),open('selection.json','x')); json.dump(dict(base=a,edit=b),open('probes.json','x')); json.dump(raw,open('answers.json','x'),indent=1)
print('answers sealed',hashlib.sha256(open('answers.json','rb').read()).hexdigest()[:16],'seconds',round(time.time()-t0))
