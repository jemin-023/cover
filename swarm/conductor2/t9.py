import sys, json, numpy as np
from qsim import *
G=[(es,be) for be in (0.0,0.5,0.8) for es in (0.02,0.035,0.05,0.075,0.1,0.15,0.2,0.3,0.5,0.75)]
wn=sys.argv[1]; h=float(sys.argv[2]); hhet=float(sys.argv[3]); lr0=float(sys.argv[4]); S=1200
if wn.startswith("ADV"):
    lam0={"ADV3":3.0,"ADV03":0.3}[wn]; lr0=lr0*0.19/15.2/np.mean([lam0,1,1,1,1])*3/0.2
def best(rule,alloc="cover",**kw):
    res={}
    for es,be in G:
        r=run(World(wn,S,5000,h=h,hhet=hhet),rule,alloc=alloc,eta_s=es,beta=be,seed=1,lr0=lr0,**kw); res[(es,be)]=r
    k=min(res,key=lambda k:res[k]['metric']); return k,res[k]
arms=[("COVER",rule_cover,{}),("top-only",rule_cover,dict(alloc="top")),
      ("SCAF.5",rule_scaffold,dict(corr=make_scaffold_corr(0.5))),
      ("EBDFC-pi",)+(lambda rc:(rc[0],dict(corr=rc[1])))(make_ebdfc(0.05,"pi")),
      ("EBDFC-dl",)+(lambda rc:(rc[0],dict(corr=rc[1])))(make_ebdfc(0.05,"dlraw"))]
out={}
for lab,rule,kw in arms:
    k,r=best(rule,**kw); out[lab]=(r['metric'],r['se'],k)
tag=f"{wn} h={h} hhet={hhet} lr0={lr0:.4g}"
cov=out["COVER"][0]; top=out["top-only"][0]
print(tag+" | "+" | ".join(f"{l} {m:.5f}({m/cov:.2f}C,{m/top:.2f}T)@{k}" for l,(m,se,k) in out.items()),flush=True)
