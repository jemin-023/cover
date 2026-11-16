"""A2.M0 Cor 4 check: exact transient E F_t (decaying eta_t) vs literal MC, M0 with drift, COVER and top-only.
Output -> transient_check_output.txt"""
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from instances import make
from m0_exact import transient
from m0_mc import simulate
lines = []
def log(s): print(s, flush=True); lines.append(s)
inst = make(1901, eta=0.05, eta_s=1.0, beta=0.5, hi=1.5)
for arm in ["cover", "top"]:
    ex = transient(inst, arm, 40, 0.05, 20, th0=np.zeros(2), rho=0.703546)[:, 0]
    mc = simulate(inst, arm, rho=0.703546, chains=20000, burn=0, rounds=40, seed=1902, eta_sched=(0.05, 20),
                  th0=np.zeros(2), record=True)
    z = (mc["curve"] - ex) / np.maximum(mc["curve_se"], 1e-300)
    log(f"{arm}: t=0,5,..,40 exact " + " ".join(f"{v:.4f}" for v in ex[::5]))
    log(f"{arm}: t=0,5,..,40 MC    " + " ".join(f"{v:.4f}" for v in mc["curve"][::5]))
    log(f"{arm}: max|z| over t=1..40 = {np.abs(z[1:]).max():.2f}, mean z^2 = {np.mean(z[1:]**2):.2f}")
open(os.path.join(HERE, "transient_check_output.txt"), "w").write("\n".join(lines) + "\n")
