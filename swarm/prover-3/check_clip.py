"""prover-3 item 4: clipped vs unclipped stationary excess (literal MC, c=2), in regimes predicted by the
norm-ratio criterion  max_k (G_k^2 + d s2/a_k) <= c^2 median_j (G_j^2 + d s2/a_j)  (clip inactive w.h.p.).
Output -> clip_check_output.txt"""
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from instances import make
from m0_exact import exact
from m0_mc import simulate
RHO = 0.703546
lines = []
def log(s): print(s, flush=True); lines.append(s)
log("clip c=2 vs unclipped, COVER and top-only, literal MC (2000 chains x 1500 rounds), common H, d=dT+dB")
for name, kw in [("signal-dominated: tau=3, sigma=0.3, d=2+6", dict(seed=1201, dT=2, dB=6, tau_top=3, tau_low=3, sigma=0.3)),
                 ("balanced (X-like tau2/s2~1): tau=1, sigma=1, d=2+6", dict(seed=1202, dT=2, dB=6, sigma=1.0)),
                 ("noise-dominated (S1-like): tau=0.1, sigma=1, d=2+6", dict(seed=1203, dT=2, dB=6, tau_top=.1, tau_low=.1, sigma=1.0))]:
    inst = make(het_H=False, eta=0.01, eta_s=1.0, beta=0.5, lo=0.5, hi=1.5, **kw)
    log(f"\n{name}: alpha={inst.alpha:.3f}")
    for arm in ["cover", "top"]:
        ex = exact(inst, arm, rho=RHO)
        r0 = simulate(inst, arm, rho=RHO, chains=2000, burn=300, rounds=1500, seed=1300)
        r1 = simulate(inst, arm, rho=RHO, chains=2000, burn=300, rounds=1500, seed=1301, clip=2.0)
        log(f"  {arm:5s}: exact unclipped {ex['excess']:.5f} | MC unclipped {r0['mean']:.5f}+-{r0['se']:.5f} | MC clipped {r1['mean']:.5f}+-{r1['se']:.5f}"
            f" | rel. change {r1['mean']/r0['mean']-1:+.1%}")
open(os.path.join(HERE, "clip_check_output.txt"), "w").write("\n".join(lines) + "\n")
