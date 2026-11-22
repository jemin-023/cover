"""rexp.py -- robustness driver for the final method (2026-11-22).

usage: rexp.py WORLD h hhet hspread lr0 D S ARM      [env WSEED; run seed = WSEED+1]

Like swarm/optim/exp.py, plus:
  * hspread: a *common* curvature spectrum inside each block (every client shares it): coordinate i of a block has
    curvature h * exp(hspread * z_i), z_i = standard-normal quantiles (i+1/2)/D (deterministic, symmetric, mean of
    log-curvature 0). Per-client heterogeneity hhet is applied on top, as in bsim.World2.
  * arm TOP: COVER's aggregation on the top-only allocation (weak clients train only the top block).
Tunes ARM over osim.GRID (60 points), best point per deployment mode; prints one line per mode (plain, PP2).
"""
import os
import sys
import warnings
from statistics import NormalDist

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "optim"))
import numpy as np  # noqa: E402
import osim  # noqa: E402
import bsim  # noqa: E402


class World3(bsim.World2):
    def __init__(self, name, S, seed, h=0.6, hhet=0.0, hspread=0.0, D=1):
        super().__init__(name, S, seed, h=h, hhet=hhet, D=D)
        if hspread > 0:
            z = np.array([NormalDist().inv_cdf((i + 0.5) / D) for i in range(D)])
            fac = np.tile(np.exp(hspread * z), 2)                      # same spectrum in top and lower block
            # rescale curvature, keep the gradient-offset scale: th_k = (c + off)/h  ->  (c + off)/(h * fac)
            self.h = self.h * fac[None, None, :]
            self.th = self.th / fac[None, None, :]
            pi = self.c["pi"]
            hp = np.einsum("k,skd->sd", pi, self.h)
            self.thstar = np.einsum("k,skd,skd->sd", pi, self.h, self.th) / hp
            self.Fstar = self.F(self.thstar)


def arm(name):
    if name == "TOP":
        return osim.rule_cover, dict(alloc="top")
    return osim.arm_factory(name)


if __name__ == "__main__":
    wn, h, hhet, hsp, lr0 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
    D, S, an = int(sys.argv[6]), int(sys.argv[7]), sys.argv[8]
    WS = int(os.environ.get("WSEED", "7200"))
    modes = {"plain": None, "PP2": -3}
    res = {}
    for es, be in osim.GRID:
        rule, kw = arm(an)
        r = osim.run(World3(wn, S, WS, h=h, hhet=hhet, hspread=hsp, D=D), rule, lr0=lr0, eta_s=es, beta=be,
                     seed=WS + 1, **kw)
        res[(es, be)] = r
    esv = sorted({g[0] for g in osim.GRID}); bmax = max(g[1] for g in osim.GRID)
    tag = f"{wn} h={h} hhet={hhet} hspread={hsp} lr0={lr0} D={D} S={S} seed={WS}"
    for mn, t0 in modes.items():
        get = (lambda r: (r["metric"], r["se"])) if t0 is None else (lambda r, t0=t0: r["pa"][t0])
        k = min(res, key=lambda k: get(res[k])[0])
        v, se = get(res[k])
        edge = k[0] in (esv[0], esv[-1]) or k[1] == bmax
        print(f"{tag} | {an} | {mn} | {v:.6f} ± {se:.6f} @ {k}{' EDGE' if edge else ''}", flush=True)
