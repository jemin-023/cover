import numpy as np
from qsim import *
# decomposition of tuned COVER's error at T=40 (each variant retuned on a small grid)
G=[(es,be) for be in (0.0,0.5,0.8) for es in (0.035,0.05,0.075,0.1,0.15,0.2,0.3,0.5,1.0)]
def best(wn,alloc,**kw):
    res={}
    for es,be in G:
        r=run(World(wn,2000,5000),rule_cover,alloc=alloc,eta_s=es,beta=be,seed=1,**kw); res[(es,be)]=r['metric']
    k=min(res,key=res.get); return k,res[k]
for wn in ["X","H","S1"]:
    out=[]
    for lab,alloc,kw in [("COVER","cover",{}),("top","top",{}),("COVER noiseless","cover",dict(noise_scale=0.0)),
                         ("COVER fullpart","cover",dict(full_part=True)),("COVER fullpart+noiseless","cover",dict(full_part=True,noise_scale=0.0)),
                         ("full-s oracle","full",{}),("full-s oracle noiseless+fullpart","full",dict(full_part=True,noise_scale=0.0))]:
        k,v=best(wn,alloc,**kw); out.append(f"{lab} {v:.4f}@{k}")
    print(wn,"\n  "+"\n  ".join(out),flush=True)
