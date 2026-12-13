"""CPU check of the S attack path (set_sketch_d10 with ATT on): runs once for seed 100 with 2 non-members per client."""
import os, sys, json, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "code", "lm"))
import numpy as np, torch
import d10_run as D, fedlora as FL
torch.set_num_threads(4)
D.N_SNON = 2
fed = FL.Fed(dev="cpu", amp=False, compile_model=False)
pools = FL.load_pools()
train, _ = FL.make_world(pools, 1.0, 100)
D.apply_patch()
D.ATT.update(on=True, fed=fed, pools=pools, seed=100, T=40, sketch_att=True, res=dict(cells=[], D=[], U=[], G=None, S=None))
t0 = time.time()
fed.set_sketch(train, np.random.default_rng([100, 2]))
S = D.ATT["res"]["S"]
for k in range(5):
    print(k, {v: S[k][v] for v in ("pc", "agg", "pcrf", "aggrf")}, "n_mem", S[k]["n_mem"])
print("secs", time.time() - t0)
