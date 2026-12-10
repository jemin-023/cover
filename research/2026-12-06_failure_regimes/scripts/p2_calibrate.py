"""Phase 2 step 0: does ftoy reproduce the GPT-2 sign pattern? [toy only]
GPT-2 target (LM9/LM10): COVER(SAFE2) - FedNova-clip  X -0.165 (20/20), QX -0.162, Q +0.009, H +0.012, S1 +0.016;
SAFE2 0 blow-ups; COVER-clip some blow-ups in X; FedAvg-n far worse in X/QX, about equal in H/Q/S1.
Seeds: toy block 2000-2999 (proposed in PHASE1.md): tuning 2000-2009, eval 2010-2059. Usage: py -3 -I p2_calibrate.py"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from ftoy import make_world, compare, paired, NB
NQ = [2400, 400, 400, 400, 400]
WORLDS = {"X": dict(rho=1.0), "QX": dict(rho=1.0, n=NQ), "Q": dict(rho=0.5, n=NQ), "H": dict(rho=0.5), "S1": dict(rho=0.0)}
ARMS = ["TOP", "COVER", "SAFE2", "FEDAVG"]
t0 = time.time()
for name, kw in WORLDS.items():
    wf = lambda s, kw=kw: make_world(s, **kw)
    hps, res = compare(wf, ARMS, range(2000, 2010), range(2010, 2060))
    ws = make_world(2010, **kw)["weak_share"]
    print(f"== {name} weak-only share {ws:.2f}  hps {hps}")
    for a in ARMS:
        F = np.array([r["F"] for r in res[a]])
        print(f"   {a:7s} median F {np.median(F):9.4f}  blow-ups {sum(r['blow'] for r in res[a])}/50")
    for a, b in [("SAFE2", "TOP"), ("COVER", "TOP"), ("SAFE2", "FEDAVG")]:
        p = paired(res, a, b)
        print(f"   {a} - {b}: median {p['med']:+.4f} (rel {p['rel_med']:+.1%}) wins {p['wins']}/{p['n']}")
print(f"[{time.time() - t0:.0f} s]")
