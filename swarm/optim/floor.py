"""floor.py -- Theorem O4 (sample floor).  (i) closed form with EXPECTED query counts r_k t (Jensen lower bound, c
known part + exact c-term), (ii) exact Bayes risk = MC risk of the oracle posterior-mean estimator inside osim.run
(bayes=True), which must match the analytic posterior variance computed from the realised counts."""
import numpy as np, osim, bsim
from qsim import WORLDS, GPT2
pi = GPT2["pi"]; evals = (25, 30, 35, 40); h = 0.6
r = np.array([40, 17.525, 7.56, 1.34526, 0.52302])          # handcalc H1
def floor_closed(wn):
    W = WORLDS[wn]; tot = 0.0; parts = []
    for b in (0, 1):
        t2, s2, mu2 = W["t2"][b], W["s2"][b], W["mu2"][b]
        A, C0 = t2 / h**2, mu2 / h**2
        vals1, vals2 = [], []
        for t in evals:
            N = r * t; B = s2 / (h**2 * N); lam = A / (A + B)
            v1 = (pi**2 * lam * B).sum(); v2 = (pi * (1 - lam)).sum()**2 / (1 / C0 + (1 / (A + B)).sum())
            vals1.append(h / 2 * v1); vals2.append(h / 2 * v2)
        parts.append((np.mean(vals1), np.mean(vals2))); tot += np.mean(vals1) + np.mean(vals2)
    return tot, parts
for wn in ("X", "H", "S1"):
    tot, parts = floor_closed(wn)
    print(f"{wn}: closed-form floor (expected counts) = {tot:.5f}   [top: own {parts[0][0]:.2e} c {parts[0][1]:.2e} | low: own {parts[1][0]:.2e} c {parts[1][1]:.2e}]")
    w = bsim.World2(wn, 2000, 7950, D=4)
    out = osim.run(w, osim.rule_cover, eta_s=0.075, beta=0.5, seed=7951, bayes=True)
    print(f"    oracle-Bayes MC risk = {out['bayes'][0]:.5f} ± {out['bayes'][1]:.5f}   (COVER at (0.075,.5) same run: {out['metric']:.5f})")
    print(f"    mean queries/client/coord by t=40 (low): {np.round(out['nq'][:, -1], 1)}  expected {np.round(r*40, 1)}")
