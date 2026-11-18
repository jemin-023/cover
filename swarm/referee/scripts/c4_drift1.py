"""Referee: one (instance, arm) exact-M0 (drift) literal MC at (eta_s,beta)=(0.3,0.5). Usage: c4_drift1.py inst arm"""
import sys, numpy as np
from c4_mc import run
import c4_mc_check as cc
name, an = sys.argv[1], sys.argv[2]; N = 50000
t2 = {"H": [0.00820024, 0.22227304], "X": [0.0384744, 0.97461536], "S1": [0.00010767, 0.01261989]}
mu2 = {"H": [0.02531756, 0.43351213], "X": [0.02893784, 0.48726221], "S1": [0.02448236, 0.42618358]}
s2 = {"H": [0.01770871, 1.0], "X": [0.01600968, 1.0], "S1": [0.01803856, 1.0]}
if name == "ADV3":
    H, sa, sg, lr0 = cc.HA, cc.samp_A, np.array([.09, .09]), cc.lrA
else:
    h = 0.6; T2, M2 = np.array(t2[name]), np.array(mu2[name]); sg = np.array(s2[name]); lr0 = 0.2
    H = np.array([h * np.eye(2)] * 5)
    def sa(rng, N):
        return (rng.standard_normal((N, 5, 2)) * np.sqrt(T2) + rng.standard_normal((N, 1, 2)) * np.sqrt(M2)) / h
A = {"PP_1_.25": ("ts", "pp", dict(lam=1., gamma=.25)), "PP_.5_.25": ("ts", "pp", dict(lam=.5, gamma=.25)),
     "PP_1_.5": ("ts", "pp", dict(lam=1., gamma=.5)), "PP_.1_.25": ("ts", "pp", dict(lam=.1, gamma=.25)),
     "FedVARP-top": ("top", "varp", {}), "MIFA-COVER": ("cover", "mifa", {}), "COVER": ("cover", "code", {}), "top-only": ("top", "code", {}), "FedVARP-COVER": ("cover", "varp", {})}
ES = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
arm, rule, kw = A[an]
_, mm, se = run(H, sa, sg, arm, rule, 40, lr0, 20, ES, 0.5, N, 4242, lin=False, **kw)
print(f"{name:5s} {an:13s} eta_s={ES} beta=.5 M0(drift) {mm:.5f}+-{se:.5f}", flush=True)
