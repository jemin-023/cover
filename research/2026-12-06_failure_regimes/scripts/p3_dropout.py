"""P3: forced dropout bursts. Prediction (PHASE1 §5, written before this run): when the strong clients drop out, SAFE2
gets degraded runs well above 0, and more than FedNova-clip. [toy only]
Setting from p3_stabcal.out (no-burst stability matches GPT-2): shared 2, low_all 1, lr0 0.3, noise 0.3; server steps
(1.0, 0.5) for COVER/SAFE2 and (0.3, 0.5) for TOP (GPT-2's tuned values in world X, LM9 rows), (1.0, 0.0) for
FedAvg-n; TOP is also shown at (1.0, 0.5) as "TOP@1". Seeds 2100-2199. A second block repeats three scenarios with the
Compose demo profile's budgets 8/4/2/1/1 (code/fl/cover_fl/profiles.py), same toy otherwise.
Explosive = largest per-round F above 2 x F(x0) or non-finite. Degraded = final F above 1.5 x the arm's no-burst median.
dF = paired final F (burst - no burst, same seed) relative to the no-burst F. Usage: py -3 -I p3_dropout.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import ftoy
from ftoy import make_world, run
KW = dict(lr0=0.3, noise=0.3)
SEEDS = range(2100, 2200)
SCEN = {"none": None, "strong 0-2 absent r1-3": (1, 3, [0, 1, 2]), "strong 0-2 absent r15-17": (15, 3, [0, 1, 2]),
        "strong 0-2 absent r15-22": (15, 8, [0, 1, 2]), "client 0 absent r15-19": (15, 5, [0]),
        "weak 3-4 absent r10-19": (10, 10, [3, 4]), "only client 4 r15-22": (15, 8, [0, 1, 2, 3])}
ARMS = ["TOP", "TOP@1", "COVER", "SAFE2", "FEDAVG"]
HP = {"TOP": (0.3, 0.5), "TOP@1": (1.0, 0.5), "COVER": (1.0, 0.5), "SAFE2": (1.0, 0.5), "FEDAVG": (1.0, 0.0)}
W = {s: make_world(s, shared=2.0, low_all=1.0) for s in SEEDS}
base = {}
for name, b in SCEN.items():
    parts = []
    for a in ARMS:
        R = [run(W[s], a.split("@")[0], s, hp=HP[a], burst=b, **KW) for s in SEEDS]
        F = np.array([r["F"] for r in R])
        if b is None:
            base[a] = F
        med0 = np.median(base[a])
        ex = sum((not np.isfinite(r["Fmax"])) or r["Fmax"] > 2 * r["F0"] for r in R)
        deg = int((~np.isfinite(F) | (F > 1.5 * med0)).sum())
        rel = (F - base[a]) / base[a]
        rel = rel[np.isfinite(rel)]
        parts.append(f"{a} expl {ex:3d} degr {deg:3d} medF {np.median(F):6.2f} dF {np.median(rel):+.1%} q90 {np.quantile(rel, .9):+.1%}")
    print(f"== {name}\n   " + "\n   ".join(parts), flush=True)
