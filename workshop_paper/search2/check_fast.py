"""Does the faster decoder give the same tokens as the original one? Compares with stored answers from Study 6's run: 84 development prompts, and 48 prompts each for the unedited and the edited model."""
from common import *
import fast
fast.on(); part=sys.argv[1]; m,tok=load(); st=json.load(open(W+'/study6_rerun/answers.json')); t=time.time()
def cmp(nm,ex,old,bs):
    o=[]
    for enc in encs(tok,ex,bs): o+=[r['ids'] for r in fast.decode(R,m,enc,128,X.STOP)]
    torch.mps.synchronize(); print(nm,'same tokens in',sum(a==b for a,b in zip(o,old)),'of',len(ex),'|',round(time.time()-t,1),'s',flush=True)
if part=='dev': cmp('unedited, development prompts',X.diagnose_inputs(),[z['ids'] for z in json.load(open(W+'/study6_rerun/selection.json'))['diagnose']],48)
else:
    L=rows('length_v1')[:48]
    if part=='base': cmp('unedited, Study 2 prompts',L,[z['ids'] for z in st['base'][:48]],48)
    else:
        u=torch.load(W+'/study6_rerun/'+DIRECTION).to('mps')
        with runner.edit_session(m,[23]): pipeline.apply_edit(m,u,[23],alpha=8,k=64); cmp('edited, Study 2 prompts',L,[z['ids'] for z in st['edit'][:48]],48)
