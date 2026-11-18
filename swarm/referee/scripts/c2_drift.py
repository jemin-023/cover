"""Referee C.2 under local drift: stationary RE-averaged excess of mix(rho) (prover-3's 'mix' arm in m0_exact) in
exact M0 (lin=False) vs M0-lin, X/H/S1 start-point inputs, H = hI, h = 0.6, constant eta, (eta_s,beta)=(0.3,0.5).
RE average exact by polarisation (excess is an even quadratic in the offsets + constant). Ratio to top-only (rho=0)."""
import sys, os, json, numpy as np
P3 = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../prover-3")); sys.path.insert(0, P3)
from m0_exact import Inst, exact
from instances import GPT2
C = 0.703546; h = 0.6
rows = [json.loads(l) for l in open(os.path.join(P3, "../../code/results/lm/tau_start.jsonl"))]
def ex(t2, s2, mu2, arm, rho, eta, lin):
    K = 5
    def q(Z):
        th = ((Z - (Z @ GPT2["pi"])[:, None]).T) / h
        inst = Inst([h * np.eye(2)] * K, th, [np.diag(s2)] * K, GPT2["pi"], GPT2["p"], GPT2["q"], GPT2["s"],
                    GPT2["weak"], [[0], [1]], eta, 0.3, 0.5)
        return exact(inst, arm, lin=lin, rho=rho, cost=C)["excess"]
    q0 = q(np.zeros((2, K))); tot = q0
    for g in range(2):
        for k in range(K):
            Z = np.zeros((2, K)); Z[g, k] = np.sqrt(t2[g]); tot += q(Z) - q0
    return tot
RHOS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, C]
for w in ["X", "H", "S1"]:
    R = [r for r in rows if r["world"] == w]
    T2 = np.mean([r["tau2"] for r in R], 0); S2 = np.mean([r["noise"] for r in R], 0)
    sc = S2[:10].sum(); t2 = np.array([T2[10:].sum(), T2[:10].sum()]) / sc; s2 = np.array([S2[10:].sum(), S2[:10].sum()]) / sc
    for eta in (0.02, 0.1):
        for lin in (True, False):
            top = ex(t2, s2, None, "top", C, eta, lin); cov = ex(t2, s2, None, "cover", C, eta, lin)
            vals = [ex(t2, s2, None, "mix", r, eta, lin) / top for r in RHOS]
            print(f"{w:2s} eta={eta} ({'M0-lin' if lin else 'M0-drift'}, eta*h*s0={eta*h*40:.2f}): COVER/top={cov/top:.3f} | mix(rho)/top rho="
                  + " ".join(f"{r:.2f}:{v:.3f}" for r, v in zip(RHOS, vals)), flush=True)
