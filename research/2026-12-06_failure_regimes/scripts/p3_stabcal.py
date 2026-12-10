"""P3 step 0: find a toy setting whose NO-burst stability matches GPT-2 (COVER-clip blows up on some seeds; SAFE2 and
FedNova-clip do not). GPT-2 server steps: COVER arms and FedNova-clip at (1.0, 0.5), FedAvg-n at (1.0, 0.0).
Explosive blow-up = largest per-round F above 2 x F(x0), or non-finite. [toy only]. Seeds 2100-2159.
Usage: py -3 -I p3_stabcal.py"""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from ftoy import make_world, run
for shared, lr0, noise in itertools.product((0.0, 2.0), (0.12, 0.2, 0.3), (0.3, 1.0)):
    line = []
    for arm in ("TOP", "COVER", "SAFE2", "FEDAVG"):
        hp = (1.0, 0.0) if arm == "FEDAVG" else (1.0, 0.5)
        R = [run(make_world(s, shared=shared, low_all=1.0), arm, s, hp=hp, lr0=lr0, noise=noise) for s in range(2100, 2160)]
        ex = sum((not np.isfinite(r["Fmax"])) or r["Fmax"] > 2 * r["F0"] for r in R)
        line.append(f"{arm} {ex:2d}/60 medF {np.median([r['F'] for r in R]):.3g}")
    print(f"shared {shared} lr0 {lr0} noise {noise}: " + " | ".join(line), flush=True)
