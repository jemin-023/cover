import sys, numpy as np
from qsim import *
G=[(es,be) for be in (0.0,0.5,0.8) for es in (0.035,0.05,0.075,0.1,0.15,0.2,0.3,0.5,0.75)]
wn=sys.argv[1]; S=1500
def best(rule,alloc="cover",**kw):
    res={}
    for es,be in G:
        r=run(World(wn,S,5000),rule,alloc=alloc,eta_s=es,beta=be,seed=1,**kw); res[(es,be)]=r
    k=min(res,key=lambda k:res[k]['metric']); return k,res[k]
for kap in (0.5,1.0):
  k,r=best(lambda c: rule_cover_w(c,kap)); print(wn,f"COVER-PW kappa={kap} {r['metric']:.5f}±{r['se']:.5f} @{k}",flush=True)
for lam in (0.5,1.0):
  for kap in (0.5,1.0):
    rule,corr=make_dfc2(lam,0.05,kap)
    k,r=best(rule,corr=corr); print(wn,f"DFC+PW lam={lam} kappa={kap} {r['metric']:.5f}±{r['se']:.5f} @{k}",flush=True)
