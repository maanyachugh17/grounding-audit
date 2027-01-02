"""The repository's decoder (rescue_v1.decode), made faster without changing its answers. Two changes: the one-token linear-attention update uses batched matrix calls and works in place, and answers that have ended leave the batch. check_fast.py compares it with stored answers from the original decoder."""
import torch
import transformers.models.qwen3_5.modeling_qwen3_5 as Q
_old=Q.torch_recurrent_gated_delta_rule
def rule(query,key,value,g,beta,initial_state=None,output_final_state=False,use_qk_l2norm_in_kernel=False,**kw):
    b,n,hk,dk=key.shape; hv,dv=value.shape[-2:]
    if n!=1 or hk!=hv or initial_state is None or not output_final_state or initial_state.dtype!=torch.float32: return _old(query,key,value,g,beta,initial_state,output_final_state,use_qk_l2norm_in_kernel,**kw)
    t=query.dtype; q,k=query.float().reshape(b*hv,1,dk),key.float().reshape(b*hv,1,dk); v=value.float().reshape(b*hv,1,dv)
    if use_qk_l2norm_in_kernel: q,k=Q.l2norm(q,dim=-1,eps=1e-6),Q.l2norm(k,dim=-1,eps=1e-6)
    d=g.float().reshape(b*hv,1,1).exp(); s=initial_state.view(b*hv,dk,dv).mul_(d); u=(v-torch.bmm(k,s))*beta.float().reshape(b*hv,1,1); s.baddbmm_(k.transpose(1,2),u)
    return torch.bmm(q/(dk**.5),s).reshape(b,1,hv,dv).to(t),initial_state
def on(): Q.torch_recurrent_gated_delta_rule=rule
def off(): Q.torch_recurrent_gated_delta_rule=_old
def keep(past,ix):
    for l in past.layers:
        for a in ('keys','values'):
            x=getattr(l,a,None)
            if isinstance(x,torch.Tensor) and x.numel(): setattr(l,a,x.index_select(0,ix))
        for a in ('conv_states','recurrent_states'):
            x=getattr(l,a,None)
            if x is not None:
                for j in range(len(x)):
                    if isinstance(x[j],torch.Tensor): x[j]=x[j].index_select(0,ix)
@torch.no_grad()
def decode(R,model,enc,cap,eos):
    ids,mask=enc['input_ids'],enc['attention_mask']; n=len(ids); past=None; live=list(range(n)); rows=[dict(ids=[],end=None) for _ in range(n)]; done=set()
    for _ in range(cap):
        s,past=R.step(model,ids,mask,past); ok=torch.isfinite(s).all(); token=s.argmax(-1); assert ok.item(),'nonfinite scores'
        for i,t in zip(live,token.tolist()):
            if i in done: continue
            if t in eos: rows[i]['end']=t; done.add(i)
            else: rows[i]['ids'].append(t)
        if len(done)==n: break
        ids=torch.cat((ids,token[:,None]),1); mask=torch.cat((mask,torch.ones_like(mask[:,:1])),1); on_=[j for j,i in enumerate(live) if i not in done]
        if len(on_)<=.85*len(live): ix=torch.tensor(on_,device=ids.device); ids,mask=ids.index_select(0,ix),mask.index_select(0,ix); keep(past,ix); live=[live[j] for j in on_]
    return rows
