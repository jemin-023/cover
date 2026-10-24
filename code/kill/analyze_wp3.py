"""WP3 analysis, as pre-registered in WORKLOG (2026-10-24): dose-response of the equal-compute coverage gain on the
6-layer net against dose_low and against measured tau_low^2 (start and end of tuned top-only training)."""
import os
import sys
import json
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from analyze import load, paired, wins, line

RES = os.path.join(os.path.dirname(__file__), "..", "results")
R, best = load(os.path.join(RES, "wp3_deepnet.json"))
tau = json.load(open(os.path.join(RES, "wp3_tau.json")))
W = ["W0_0", "W0_0.15", "W0_0.4", "W0.1_0.15", "W0.2_0.15", "W0.3_0.15", "W0.45_0.15", "W0.6_0.15"]
S = range(10)


def spearman(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


print("tuned:", best)
print(f"\n{'world':11s} {'G = F(FedNova) - F(deep)':>28s} {'worst diff':>22s} {'mixt diff':>22s}  tau_low^2 start / end   "
      "tau_top^2 end   F_pi FedNova")
G, TL0, TL1 = [], [], []
for w in W:
    x = paired(R, w, "FedNova+deep", "FedNova", "xent", S)
    G.append(-x.mean())
    TL0.append(np.mean(tau[w]["start"]["low"]))
    TL1.append(np.mean(tau[w]["end"]["low"]))
    fn = np.mean([R[(w, "FedNova", s)]["xent"] for s in S])
    print(f"{w:11s} {-x.mean():+.4f} ± {x.std(ddof=1):.4f} ({wins(x, 'xent')}/10)   "
          f"{line(paired(R, w, 'FedNova+deep', 'FedNova', 'worst', S), 'worst'):>22s} "
          f"{line(paired(R, w, 'FedNova+deep', 'FedNova', 'mixt', S), 'mixt'):>22s}  "
          f"{TL0[-1]:.2e} / {TL1[-1]:.2e}   {np.mean(tau[w]['end']['top']):.2e}   {fn:.4f}")
dose = [0.0, 0.1, 0.2, 0.3, 0.45, 0.6]
idx = [W.index(w) for w in ("W0_0.15", "W0.1_0.15", "W0.2_0.15", "W0.3_0.15", "W0.45_0.15", "W0.6_0.15")]
r_dose = spearman(dose, [G[i] for i in idx])
r_tau_end = spearman(TL1, G)
r_tau_start = spearman(TL0, G)
print(f"\nP1 Spearman(dose_low, G) over the dose_top = 0.15 series = {r_dose:.2f} (need >= 0.8);  "
      f"Spearman(tau_low^2 end, G) over all 8 worlds = {r_tau_end:.2f} (need >= 0.8);  [start-point tau: {r_tau_start:.2f}]")
print(f"   P1: {'MET' if r_dose >= 0.8 and r_tau_end >= 0.8 else 'NOT MET'}")
ok2 = True
for w in ("W0_0", "W0_0.15", "W0_0.4"):
    x, y = paired(R, w, "FedNova+deep", "FedNova", "xent", S), paired(R, w, "FedNova+deep", "FedNova", "worst", S)
    c = x.mean() <= 0.01 and y.mean() >= -0.01
    ok2 &= c
    print(f"P2 {w}: F_pi diff {x.mean():+.4f}, worst diff {y.mean():+.4f} -> {'harmless' if c else 'HARM'}")
print(f"   P2: {'MET' if ok2 else 'NOT MET'}")
x = paired(R, "W0.6_0.15", "FedNova+deep", "FedNova", "xent", S)
print(f"P3 W0.6_0.15 wins {wins(x, 'xent')}/10 -> {'MET' if wins(x, 'xent') >= 8 else 'NOT MET'}")
g0, g6 = G[W.index("W0_0")], G[W.index("W0.6_0.15")]
print(f"P4 G(W0_0) = {g0:+.4f} vs 0.25 G(W0.6) = {0.25 * g6:+.4f} -> {'MET' if g0 <= 0.25 * g6 else 'NOT MET'}")
A = np.vstack([np.ones(len(G)), TL1]).T
coef = np.linalg.lstsq(A, np.array(G), rcond=None)[0]
print(f"\nlinear fit G = {coef[0]:+.4f} + {coef[1]:.3g} * tau_low^2(end)   (Thm 7.1: floor ∝ D_low tau_low^2)")
