"""Referee attack on C.3 (PW-COVER), Conductor Q2/Q3: heterogeneous curvature with zero START-POINT gradient
heterogeneity. H_k = lam_k I, theta_k = c/lam_k * 1, so grad F_k(0) = -c*1 for every k: the server's tau^2 estimate
(fedlora.tau2 at B = 0, the method's stated input) is 0, PW collapses to step-proportional weights (FedAvg-like),
yet the optima differ and the target is argmin F_pi. Also checks the gate (iv): with t2_hat = 0 the estimated
objective J_hat ranks PW first by construction.
Uses prover-3's simulator read-only (swarm/prover-3/m0_mc.py, method.py). Seeds >= 1000."""
import sys, os
import numpy as np
P3 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "prover-3")
sys.path.insert(0, os.path.abspath(P3))
from m0_exact import Inst
from m0_mc import simulate
from method import weight_lookup, evaluate
from crossover import R_HB
from instances import GPT2

C = 0.703546
for lam0, c, sig in [(3.0, 1.0, 0.3), (5.0, 1.0, 0.3), (3.0, 1.0, 1.0), (0.3, 1.0, 0.3)]:
    lam = np.array([lam0, 1.0, 1.0, 1.0, 1.0])
    d = 2
    H = [l * np.eye(d) for l in lam]
    th = np.array([c / l * np.ones(d) for l in lam])
    Sig = [sig ** 2 * np.eye(d)] * 5
    eta, eta_s, beta = 0.19 / 15.2 / lam.mean(), 1.0, 0.9
    inst = Inst(H, th, Sig, GPT2["pi"], GPT2["p"], GPT2["q"], GPT2["s"], GPT2["weak"], [[0], [1]], eta, eta_s, beta)
    R = R_HB(inst.alpha * lam.mean(), beta)
    t2_hat = np.array([1e-9, 1e-9])            # start-point estimate: all gradients at 0 coincide
    s2 = np.array([sig ** 2, sig ** 2])
    wf = weight_lookup(inst, "cover", t2_hat, s2, R, rho=C)
    res = {}
    for name, arm, w in [("COVER", "cover", None), ("top-only", "top", None), ("PW(t2_hat=0)", "cover", wf)]:
        for lin in (True, False):
            r = simulate(inst, arm, rho=C, chains=800, burn=600, rounds=1500, seed=2000, lin=lin, wfun=w)
            res[(name, lin)] = (r["mean"], r["se"])
    ev = evaluate(inst, "cover", t2_hat, s2, R, rho=C)
    et = evaluate(inst, "top", t2_hat, s2, R)
    print(f"lam0={lam0} sigma={sig} R_HB={R:.2f}  gate J_hat: COVER {ev['J_uniform']:.3e}  PW {ev['J_opt']:.3e}"
          f"  top {et['J_uniform']:.3e}  -> gate picks {'PW' if ev['J_opt'] <= min(ev['J_uniform'], et['J_uniform']) else 'other'}")
    for lin in (True, False):
        print("   " + ("M0-lin " if lin else "M0-drift") + "  " +
              "  ".join(f"{n} {res[(n, lin)][0]:.4f}+-{res[(n, lin)][1]:.4f}" for n in ("COVER", "top-only", "PW(t2_hat=0)")))
