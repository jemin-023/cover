"""Referee: literal MC (c4_mc.py) vs prover-3 engine T=40 numbers (C4_T40_X.txt / C4_T40_ADV3.txt)."""
import sys, time, numpy as np
from c4_mc import run
h = 0.6
t2 = np.array([0.0384744, 0.97461536]); mu2 = np.array([0.02893784, 0.48726221]); s2 = np.array([0.01600968, 1.0])
def samp_X(rng, N):
    z = rng.standard_normal((N, 5, 2)) * np.sqrt(t2); mu = rng.standard_normal((N, 1, 2)) * np.sqrt(mu2)
    return (z + mu) / h
HX = np.array([h * np.eye(2)] * 5)
lam = np.array([3., 1, 1, 1, 1]); HA = np.array([l * np.eye(2) for l in lam])
def samp_A(rng, N):
    return np.broadcast_to((1 / lam)[None, :, None] * np.ones((1, 5, 2)), (N, 5, 2)).copy()
lrA = 0.19 / 15.2 / lam.mean() * 3
if __name__ == "__main__":
  N = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
  cases = [
   ("X", "P&P eps=.5 gam=.25", HX, samp_X, s2, "ts", "pp", 0.2, dict(lam=.5, gamma=.25), 0.02842),
   ("X", "FedVARP-COVER", HX, samp_X, s2, "cover", "varp", 0.2, {}, 0.03445),
   ("X", "COVER", HX, samp_X, s2, "cover", "code", 0.2, {}, 0.04870),
   ("ADV3", "P&P eps=.5 gam=.5", HA, samp_A, np.array([.09, .09]), "ts", "pp", lrA, dict(lam=.5, gamma=.5), 0.00800),
   ("ADV3", "FedVARP-COVER", HA, samp_A, np.array([.09, .09]), "cover", "varp", lrA, {}, 0.00090),
  ]
  for inst, nm, H, sa, sg, arm, rule, lr0, kw, eng in cases:
      t0 = time.time()
      tr, mm, se = run(H, sa, sg, arm, rule, 40, lr0, 20, 0.3, 0.5, N, 1000 + len(nm), lin=True, **kw)
      print(f"{inst:5s} {nm:22s} MC(lin) {mm:.5f} +- {se:.5f}  engine {eng:.5f}  z={(mm-eng)/se:+.2f}  ({time.time()-t0:.0f}s)", flush=True)
