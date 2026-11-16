"""Exploratory (NOT a claim): equal-compute step SPLIT for weak clients.  phi = fraction of the weak budget spent on
full-depth steps: a_full = floor(phi*rho*s + u) full-depth steps, then a_top = floor((1-phi)*s + u) top-only steps
(expected cost = s top-step units for every phi).  phi=0 ~ top-only FedNova, phi=1 = COVER.  Reports normalised per
block by the steps that touched the block (counts), FedNova-uniform aggregation, tau_eff rescale.  Step engine."""
import json
import sys
import numpy as np
from m0_sim import make_world, Algo, simulate


def make_split(phi):
    def alloc(w, rho, U, t):
        S = U.shape[0]
        weak = w.lowest > 0
        a1 = np.broadcast_to(w.s, (S, w.K)).copy()
        a2 = np.zeros((S, w.K), int)
        a1[:, weak] = np.floor(phi * rho * w.s[weak] + U[:, weak]).astype(int)
        a2[:, weak] = np.floor((1 - phi) * w.s[weak] + U[:, weak]).astype(int)
        low2 = np.broadcast_to(w.lowest, (S, w.K)).copy()
        return [(a1, np.zeros((S, w.K), int)), (a2, low2)]
    return alloc


out = []
PHI = (0.0, 0.25, 0.5, 0.75, 1.0)
for sig in (0.25, 1.0, 3.0):
    for tl in (0.25, 1.0):
        w = make_world(seed=1000, gamma=0.3, h_het=0.5, tau_low=tl, sigma=sig)
        row = dict(sigma=sig, tau_low=tl, ex={})
        for phi in PHI:
            r = simulate(w, Algo(arm=f"split{phi}", lr0=0.02, alloc=make_split(phi)), T=1500, S=100, seed=1400,
                         engine="step", keep_traj=False)
            row["ex"][phi] = r["stat_excess"]
        out.append(row)
        best = min(row["ex"], key=row["ex"].get)
        print(f"sigma={sig} tau_low={tl}: " + " ".join(f"phi{k}:{v:.3e}" for k, v in row["ex"].items()) +
              f" | argmin phi={best}", flush=True)
json.dump(out, open("explore_split.json", "w"), indent=1)
