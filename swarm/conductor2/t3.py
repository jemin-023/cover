import sys, numpy as np
from qsim import *
G=[(es,be) for be in (0.0,0.5,0.8) for es in (0.035,0.05,0.075,0.1,0.15,0.2,0.3,0.5,0.75,1.0)]
wn=sys.argv[1]; S=1500
def best(rule,alloc="cover",**kw):
    res={}
    for es,be in G:
        r=run(World(wn,S,5000),rule,alloc=alloc,eta_s=es,beta=be,seed=1,**kw); res[(es,be)]=r
    k=min(res,key=lambda k:res[k]['metric']); return k,res[k]
for lab,rule,kw in [("COVER",rule_cover,{}),("top-only",rule_cover,dict(alloc="top")),
                    ("COVER-eq1",rule_cover,dict(nsteps=1)),("COVER-eq2",rule_cover,dict(nsteps=2)),
                    ("SCAFFOLD-COVER",rule_scaffold,dict(corr=scaffold_corr)),
                    ("SCAFFOLD-top",rule_scaffold,dict(alloc="top",corr=scaffold_corr))]:
    k,r=best(rule,**kw); print(wn,f"{lab:16s} {r['metric']:.5f}±{r['se']:.5f} @{k}",flush=True)
