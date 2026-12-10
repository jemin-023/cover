"""P3b: the same dropout bursts with the Compose demo profile's budgets 8/4/2/1/1 (code/fl/cover_fl/profiles.py).
Weak devices under COVER take floor(0.7 + u) = 0 or 1 full-depth steps. Everything else as p3_dropout (toy setting,
server steps, seeds 2100-2199). [toy only]: the demo also uses 2-sequence batches, 32-token sequences and few rounds,
none of which the toy models. Usage: py -3 -I p3_demo_budgets.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import ftoy
from ftoy import make_world, run
ftoy.S = np.array([8, 4, 2, 1, 1]); ftoy.TAU_EFF = float(ftoy.S.mean())
KW = dict(lr0=0.3, noise=0.3)
SEEDS = range(2100, 2200)
SCEN = {"none": None, "strong 0-2 absent r15-17": (15, 3, [0, 1, 2]), "only client 4 r15-22": (15, 8, [0, 1, 2, 3])}
ARMS = ["TOP", "COVER", "SAFE2", "FEDAVG"]
HP = {"TOP": (0.3, 0.5), "COVER": (1.0, 0.5), "SAFE2": (1.0, 0.5), "FEDAVG": (1.0, 0.0)}
W = {s: make_world(s, shared=2.0, low_all=1.0) for s in SEEDS}
base = {}
for name, b in SCEN.items():
    parts = []
    for a in ARMS:
        R = [run(W[s], a, s, hp=HP[a], burst=b, **KW) for s in SEEDS]
        F = np.array([r["F"] for r in R])
        if b is None:
            base[a] = F
        ex = sum((not np.isfinite(r["Fmax"])) or r["Fmax"] > 2 * r["F0"] for r in R)
        rel = (F - base[a]) / base[a]
        rel = rel[np.isfinite(rel)]
        parts.append(f"{a:6s} expl {ex:3d} medF {np.median(F):7.2f} dF {np.median(rel):+.1%} q90 {np.quantile(rel, .9):+.1%}")
    print(f"== demo budgets: {name}\n   " + "\n   ".join(parts), flush=True)
