import sys, numpy as np
from qsim import *
G=[(es,be) for be in (0.0,0.5,0.8) for es in (0.035,0.05,0.075,0.1,0.15,0.2,0.3,0.5)]
wn=sys.argv[1]; S=1500
def best(rule,alloc="cover",**kw):
    res={}
    for es,be in G:
        r=run(World(wn,S,5000),rule,alloc=alloc,eta_s=es,beta=be,seed=1,**kw); res[(es,be)]=r
    k=min(res,key=lambda k:res[k]['metric']); return k,res[k]
for lam in (0.5,1.0):
    for gmin in (0.05,0.2,0.5):
        rule,corr=make_dfc(lam,gmin)
        k,r=best(rule,corr=corr); print(wn,f"DFC lam={lam} gmin={gmin} {r['metric']:.5f}±{r['se']:.5f} @{k}",flush=True)
