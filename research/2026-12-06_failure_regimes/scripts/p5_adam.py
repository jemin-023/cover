"""P5: local AdamW (no weight decay; fresh moments each round) instead of local SGD. Prediction (PHASE1 §5): COVER's
gain over top-only shrinks by at least half; fewer blow-ups. Low confidence. [toy only]
Setting: the best calibration config of p2_calgrid (shared 1, low_all 1, lr0 0.06). World X (rho 1) and S1 (rho 0).
Per (optimiser, arm): server (eta_s, beta) from MOM and, for Adam, the local lr from {0.003, 0.01, 0.03, 0.1}, tuned by
median F on seeds 2300-2305; evaluated on 2310-2359. Gain = paired median (F_SAFE2 - F_TOP) / F_TOP.
Usage: py -3 -I p5_adam.py"""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from ftoy import make_world, run, MOM
KW = dict(lr0=0.06)
def wf(rho):
    return {s: make_world(s, rho=rho, shared=1.0, low_all=1.0) for s in list(range(2300, 2306)) + list(range(2310, 2360))}
for rho, name in ((1.0, "X"), (0.0, "S1")):
    W = wf(rho)
    res = {}
    for opt, arm in itertools.product(("sgd", "adam"), ("TOP", "SAFE2")):
        grid = [(hp, None) for hp in MOM] if opt == "sgd" else [(hp, a) for hp in MOM for a in (0.003, 0.01, 0.03, 0.1)]
        best = min(grid, key=lambda g: np.median([run(W[s], arm, s, hp=g[0], local=opt, adam_lr=g[1], **KW)["F"]
                                                  for s in range(2300, 2306)]))
        R = [run(W[s], arm, s, hp=best[0], local=opt, adam_lr=best[1], **KW) for s in range(2310, 2360)]
        res[(opt, arm)] = R
        ex = sum((not np.isfinite(r["Fmax"])) or r["Fmax"] > 2 * r["F0"] for r in R)
        print(f"{name} {opt:4s} {arm:5s} tuned {best}  median F {np.median([r['F'] for r in R]):.4f}  explosive {ex}/50", flush=True)
    for opt in ("sgd", "adam"):
        d = np.array([(a["F"] - b["F"]) / b["F"] for a, b in zip(res[(opt, "SAFE2")], res[(opt, "TOP")])])
        d = d[np.isfinite(d)]
        print(f"  {name} {opt}: SAFE2 vs TOP relative median {np.median(d):+.1%}, wins {(d < 0).sum()}/{len(d)}")
