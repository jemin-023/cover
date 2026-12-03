"""Paired comparison rtr+trc vs rtr (and kappa sensitivity) in the D1 toy. Usage: toy_pair.py lo hi"""
import sys, numpy as np
from toy_trc import run
lo, hi = int(sys.argv[1]), int(sys.argv[2])
for eta in (0.08, 0.12, 0.16):
    A = [run("rtr", s, eta=eta) for s in range(lo, hi)]
    B = [run("rtr+trc", s, eta=eta) for s in range(lo, hi)]
    d = np.array([b["F"] - a["F"] for a, b in zip(A, B)])
    do = np.array([b["osc"] - a["osc"] for a, b in zip(A, B)])
    FA = np.array([a["F"] for a in A]); FB = np.array([b["F"] for b in B])
    print(f"eta {eta}: n={len(d)} dF median {np.median(d):+.3f} mean {d.mean():+.3f} wins {(d<0).sum()}  "
          f"dOsc median {np.median(do):+.3f} wins {(do<0).sum()}  q95 F rtr {np.quantile(FA,.95):.2f} rtr+trc {np.quantile(FB,.95):.2f}  "
          f"blow rtr {sum(a['blow'] for a in A)} rtr+trc {sum(b['blow'] for b in B)}")
