"""Calibration grid for ftoy's two knobs (shared, low_all) and lr0, against GPT-2 LM9 improvement ratios
(improvement = untrained F - final F, medians):  COVER/FedNova  X 1.55  H 0.98  S1 0.96;  FedAvg/FedNova X 0.03 H 0.98
S1 1.01; FedNova-clip and SAFE2 0 blow-ups. [toy only]. Fitting knobs on the same worlds means calibration, not
validation. Seeds: tune 2000-2005, eval 2010-2039. Usage: py -3 -I p2_calgrid.py"""
import os, sys, itertools, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from ftoy import make_world, compare
TGT = {"X": (1.55, 0.03), "H": (0.98, 0.98), "S1": (0.96, 1.01)}
RHO = {"X": 1.0, "H": 0.5, "S1": 0.0}
ARMS = ["TOP", "COVER", "SAFE2", "FEDAVG"]
t0 = time.time()
rows = []
for shared, low_all, lr0 in itertools.product((1.0, 2.0, 4.0), (1.0, 0.5, 0.25), (0.12, 0.06)):
    err, desc = 0.0, []
    for w, rho in RHO.items():
        wf = lambda s: make_world(s, rho=rho, shared=shared, low_all=low_all)
        hps, res = compare(wf, ARMS, range(2000, 2006), range(2010, 2040), lr0=lr0)
        imp = {a: np.median([r["F0"] - r["F"] if np.isfinite(r["F"]) else -1e9 for r in res[a]]) for a in ARMS}
        rc, ra = imp["SAFE2"] / imp["TOP"], imp["FEDAVG"] / imp["TOP"]
        bl = {a: sum(r["blow"] for r in res[a]) for a in ARMS}
        err += np.log(max(rc, 1e-3) / TGT[w][0]) ** 2 + 0.25 * (ra - TGT[w][1]) ** 2 + 0.01 * (bl["TOP"] + bl["SAFE2"])
        desc.append(f"{w}: S/T {rc:.2f} A/T {ra:+.2f} blow T{bl['TOP']} C{bl['COVER']} S{bl['SAFE2']} A{bl['FEDAVG']}")
    rows.append((err, shared, low_all, lr0, desc))
    print(f"shared {shared} low_all {low_all} lr0 {lr0}: err {err:.3f} | " + " | ".join(desc), flush=True)
rows.sort(key=lambda r: r[0])
print("BEST:", rows[0][:4])
print(f"[{time.time() - t0:.0f} s]")
