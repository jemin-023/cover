"""Referee: does the C.4 T=40 ranking survive local drift? Literal MC (c4_mc.py) in exact M0 (lin=False) vs M0-lin,
at the grid point every arm chose, (eta_s, beta) = (0.3, 0.5). Usage: c4_drift.py <X|H|S1|ADV3>"""
import sys, numpy as np
from c4_mc import run
import c4_mc_check as cc   # instance definitions (runs nothing at import? guarded below)
name = sys.argv[1]; N = 100000
t2 = {"X": [0.0384744, 0.97461536], "H": [0.00820024, 0.22227304], "S1": [0.00010767, 0.01261989]}
mu2 = {"X": [0.02893784, 0.48726221], "H": [0.02531756, 0.43351213], "S1": [0.02448236, 0.42618358]}
s2 = {"X": [0.01600968, 1.0], "H": [0.01770871, 1.0], "S1": [0.01803856, 1.0]}
if name == "ADV3":
    H, sa, sg, lr0 = cc.HA, cc.samp_A, np.array([.09, .09]), cc.lrA
else:
    h = 0.6; T2, M2 = np.array(t2[name]), np.array(mu2[name]); sg = np.array(s2[name]); lr0 = 0.2
    H = np.array([h * np.eye(2)] * 5)
    def sa(rng, N):
        return (rng.standard_normal((N, 5, 2)) * np.sqrt(T2) + rng.standard_normal((N, 1, 2)) * np.sqrt(M2)) / h
arms = [("COVER", "cover", "code", {}), ("top-only", "top", "code", {}), ("FedVARP-COVER", "cover", "varp", {}),
        ("FedVARP-top", "top", "varp", {}), ("MIFA-COVER", "cover", "mifa", {}),
        ("MIFA-EMA.25-COVER", "cover", "mifa", dict(mem_gamma=.25)),
        ("P&P 1,.25", "ts", "pp", dict(lam=1., gamma=.25)), ("P&P .5,.25", "ts", "pp", dict(lam=.5, gamma=.25)),
        ("P&P 1,.5", "ts", "pp", dict(lam=1., gamma=.5)), ("P&P .1,.25", "ts", "pp", dict(lam=.1, gamma=.25))]
print(f"referee c4_drift {name}: N={N}, (eta_s,beta)=(0.3,0.5), lr0={lr0:.4f}; metric mean E F at t=25,30,35,40", flush=True)
for nm, arm, rule, kw in arms:
    r = []
    for lin in (True, False):
        _, mm, se = run(H, sa, sg, arm, rule, 40, lr0, 20, 0.3, 0.5, N, 4242, lin=lin, **kw)
        r.append((mm, se))
    print(f"  {nm:20s} M0-lin {r[0][0]:.5f}+-{r[0][1]:.5f}   M0(drift) {r[1][0]:.5f}+-{r[1][1]:.5f}", flush=True)
