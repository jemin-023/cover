"""Fix candidates for SAFE2 under dropout, toy DEV seeds 2500-2549 (selection only; confirm on 2600-2699). [toy only]
SAFE2-pm: server delta of block l scaled by the pi-mass of its reporters (= 1 with full participation).
SAFE2-hold1: no server step in rounds with <= 1 reporter.
Columns: expl / D1 as p_scen.py; F = median final F; dF = median / q90 paired change vs the same arm's no-event run;
vsSAFE2 = paired wins of the arm against SAFE2 in the same scenario; vsFA = wins against FedAvg-n; vsTOP against TOP.
Usage: py -3 -I p_fix.py [seed0 seed1]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dtoy import ftoy, run, window

KW = dict(lr0=0.3, noise=0.3)
s0, s1 = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (2500, 2550)
SEEDS = range(s0, s1)
T = 40
SCEN = {"none": {}, "S3": dict(absent=window(T, 15, 3, [0, 1, 2])), "S8": dict(absent=window(T, 15, 8, [0, 1, 2])),
        "D0": dict(absent=window(T, 15, 25, [0])), "D4": dict(absent=window(T, 15, 25, [4])),
        "DM": dict(absent=window(T, 15, 25, [0, 1, 2])), "RJ": dict(absent=window(T, 15, 10, [0])),
        "CH": dict(av=[.5] * 5, md=[.3] * 5)}
ARMS = {"SAFE2": ("SAFE2", (1.0, 0.5), None), "SAFE2-pm": ("SAFE2", (1.0, 0.5), "pm"),
        "SAFE2-hold1": ("SAFE2", (1.0, 0.5), "hold1"), "TOP": ("TOP", (0.3, 0.5), None),
        "FEDAVG": ("FEDAVG", (1.0, 0.0), None)}
W = {s: ftoy.make_world(s, shared=2.0, low_all=1.0) for s in SEEDS}
out = {}
for name, kw in SCEN.items():
    out[name] = {a: [run(W[s], arm, s, hp=hp, fix=fx, **kw, **KW) for s in SEEDS] for a, (arm, hp, fx) in ARMS.items()}
print(f"seeds {s0}-{s1 - 1}")
for name in SCEN:
    print(f"== {name}")
    for a in ARMS:
        R = out[name][a]
        B = out["none"][a]
        F = np.array([r["F"] for r in R])
        dF = np.array([(r["F"] - b["F"]) / b["F"] for r, b in zip(R, B)])
        dF = dF[np.isfinite(dF)]
        expl = sum((not np.isfinite(r["Fmax"])) or r["Fmax"] > 2 * r["F0"] for r in R)
        d1 = sum(r["blow"] for r in R)
        w = lambda o: sum(r["F"] < x["F"] for r, x in zip(R, out[name][o]))
        print(f"   {a:12s} expl {expl:3d} D1 {d1:3d} F {np.median(F):7.3f} dF {np.median(dF):+7.1%} / {np.quantile(dF, .9):+7.1%}"
              f"  vsSAFE2 {w('SAFE2'):3d}  vsTOP {w('TOP'):3d}  vsFA {w('FEDAVG'):3d} /{len(R)}")
