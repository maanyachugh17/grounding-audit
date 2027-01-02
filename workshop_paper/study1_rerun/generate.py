"""Study 1 once: unedited, strength zero, edited. Uses the repository's generate_batch unchanged."""
from common import *
import hashlib
assert not os.path.exists('answers.json'),'already run'; ex=load_jsonl(G+'/data/confirm_v1.jsonl'); dev='mps'; t0=time.time(); m,t=load(dev); cfg=json.load(open(G+'/runs/confirm_v1/config.json')); assert (cfg['batch_size'],cfg['max_new_tokens'],cfg['dtype'],len(ex))==(96,128,'fp32',312)
def draw():
    o={}
    for split in ('test','holdout'):
        e=[x for x in ex if x.split==split]; o.update(zip([x.id for x in e],runner.generate_batch(m,t,[pipeline.build_prompt(t,x.question,x.context) for x in e],cfg['max_new_tokens'],dev,cfg['batch_size'])))
    return [o[x.id] for x in ex]
raw={'base':draw()}
with runner.edit_session(m,[23]): edit(m,0,'confirm_v1'); print('strength zero identical to unedited:',raw['base']==draw())
with runner.edit_session(m,[23]): edit(m,8,'confirm_v1'); raw['winner']=draw()
assert runner.weights_fingerprint(m)==FP; json.dump(raw,open('answers.json','x'),indent=1); print('answers sealed',hashlib.sha256(open('answers.json','rb').read()).hexdigest()[:16],'seconds',round(time.time()-t0))
