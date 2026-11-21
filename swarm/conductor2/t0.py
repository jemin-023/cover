import time, numpy as np
from qsim import *
for wn in ["X","H","S1"]:
    for alloc in ["cover","top"]:
        row=[]
        for es,be in [(0.3,0.5),(0.15,0.5),(0.075,0.5),(0.035,0.5)]:
            r=run(World(wn,4000,5000),rule_cover,alloc=alloc,eta_s=es,beta=be,seed=1)
            row.append(f"({es},{be}) {r['metric']:.4f}±{r['se']:.4f}")
        print(wn,alloc," | ".join(row),flush=True)
