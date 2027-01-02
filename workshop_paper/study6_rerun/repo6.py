"""The repository's cross_v1.py and rescue_v1.py with one change, made in memory: the device name 'xpu' becomes 'mps'."""
import os,sys,importlib.util
G,S=os.environ['G'],os.environ['S']; sys.path.insert(0,G); sys.dont_write_bytecode=True; os.environ['HF_HUB_OFFLINE']='1'
def mod(name):
    src=open(f'{G}/{name}.py').read(); new=src.replace("'xpu'","'mps'"); assert new!=src
    m=importlib.util.module_from_spec(importlib.util.spec_from_loader(name,loader=None)); m.__file__=f'{G}/{name}.py'; sys.modules[name]=m; exec(compile(new,m.__file__,'exec'),m.__dict__); return m
R=mod('rescue_v1'); X=mod('cross_v1'); assert X.R is R
