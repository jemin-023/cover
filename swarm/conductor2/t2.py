import numpy as np
from qsim import *
G=[(es,be) for be in (0.0,0.5,0.8) for es in (0.035,0.05,0.075,0.1,0.15,0.2,0.3,0.5,1.0)]
def best(wn,alloc,c,**kw):
    res={}
    for es,be in G:
        w=World(wn,1500,5000,c=c); r=run(w,rule_cover,alloc=alloc,eta_s=es,beta=be,seed=1,**kw); res[(es,be)]=r['metric']
    k=min(res,key=res.get); return k,res[k]
for wn in ["X"]:
    for lab,s in [("s=40 all",[40]*5),("s=2 all",[2]*5),("s=(40,20,10,4,2)",[40,20,10,4,2])]:
        c=dict(GPT2); c["s"]=np.array(s); c["weak"]=np.zeros(5,bool)
        k,v=best(wn,"cover",c,full_part=True,noise_scale=0.0)
        print(wn,lab,"noiseless fullpart, all full depth:",f"{v:.5f}@{k}",flush=True)
