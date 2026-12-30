"""Qwen3.5 length control, reusing the pinned match_v1 implementation."""
import argparse
import os
from pathlib import Path
import match_v1 as m
from length_v1 import ROOT, require, read, sha

m.PARENT='4c68ffc431b9316d87a434bb92f427a89239fd0d'
m.RAW='0a0b23c0ff7aa61d4f6b6dd798d9994bcb9d9e2abc9fceb68326d4875d6abbd7'
m.TAG='prereg/cross_match_v1'
m.RUN=ROOT/'runs/cross_match_v1'
SOURCE=ROOT.parent/'grounding-audit-cross_v1'/'runs/cross_v1'

def source(folder):
    import cross_v1 as c
    complete=read(folder/'complete.json')
    require(complete['commit']==m.PARENT and sha(folder/'private.json')==complete['raw_sha']==m.RAW,'source')
    require(c.provenance.dependency_versions()==m.L.CFG['versions'],'versions')
    tok=c.tokenizer()
    def decode(x):
        return tok.decode(x,skip_special_tokens=True)
    arms=read(folder/'private.json')['arms']
    ex,ids,target,excluded=[],[],[],[]
    for e,a,b in zip(m.L.inputs(),arms['edit'],arms['rescue'],strict=True):
        x,y=a['ids'],b['ids']
        require(max(len(x),len(y))<=128 and decode(x)==a['text'] and decode(y)==b['text'],'decoder')
        if b['forced_continue']:
            require(y[:len(x)]==x and len(y)>len(x),'extension')
            excluded.append(e['condition'])
            continue
        require(x[:len(y)]==y and b['forced_stop']==int(len(y)<len(x)),'prefix')
        ex.append(e)
        ids.append(x)
        target.append(len(y))
    require(sorted(excluded)==['contradicting']*2+['supporting'],'extensions')
    require(len(ex)==429 and sum(len(x)>k for x,k in zip(ids,target))==112,'size')
    return ex,ids,target,decode

if __name__=='__main__':
    os.environ['HF_HUB_OFFLINE']='1'
    ap=argparse.ArgumentParser()
    ap.add_argument('cmd',choices=['check','export','compare','lock','score'])
    ap.add_argument('--source',type=Path,default=SOURCE)
    args=ap.parse_args()
    ex,ids,target,decode=source(args.source)
    if args.cmd=='check':
        print('Verified source and decoder, 429 eligible and 3 extensions. No cuts.')
    else:
        head=m.frozen()
        prepared=None
        if args.cmd in ('export','score'):
            require(not m.RUN.exists() if args.cmd=='export' else (m.RUN/'locked.json').is_file(),'run state')
            prepared=(list(map(len,ids)),target,*m.prepare(ex,ids,target,decode))
            require(m.frozen()==head,'checkout changed')
        if args.cmd=='export':
            m.export(ex,prepared[-1],head)
        else:
            m.review(args.cmd,ex,head,prepared)
