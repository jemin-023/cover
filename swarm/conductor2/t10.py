import sys, numpy as np
from qsim import *
G=[(es,be) for be in (0.0,0.5,0.8) for es in (0.035,0.05,0.075,0.1,0.15,0.2,0.3,0.5)]
wn=sys.argv[1]; S=1500
def best(rule,alloc="cover",**kw):
    res={}
    for es,be in G:
        r=run(World(wn,S,5000),rule,alloc=alloc,eta_s=es,beta=be,seed=1,**kw); res[(es,be)]=r
    k=min(res,key=lambda k:res[k]['metric']); return k,res[k]
rule,corr=make_ebdfc(0.05,"pi")
k,r=best(rule,alloc="top",corr=corr); print(wn,f"EBDFC-pi on TOP-ONLY allocation {r['metric']:.5f}±{r['se']:.5f} @{k}",flush=True)
