"""exp.py WORLD h hhet lr0 D S ARM  [env WSEED, default 7000; run seed = WSEED+1]
Tunes ARM over osim.GRID (60 points, same for all arms) separately for each deployment mode (plain iterate, PA with
t0 in {3,5,8,12,ceil(t/2)}), prints one line per mode: tag | arm | mode | best ± se @ (eta_s,beta) [EDGE]."""
import sys, os, warnings
warnings.filterwarnings("ignore")
import numpy as np, osim, bsim
wn, h, hhet, lr0, D, S, arm = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
WS = int(os.environ.get("WSEED", "7000"))
modes = {"plain": None, "PA3": 3, "PA5": 5, "PA8": 8, "PA12": 12, "PAhalf": -2, "PP2": -3, "PP4": -4, "PP8": -5}
res = {}
for es, be in osim.GRID:
    rule, kw = osim.arm_factory(arm)
    r = osim.run(bsim.World2(wn, S, WS, h=h, hhet=hhet, D=D), rule, lr0=lr0, eta_s=es, beta=be, seed=WS + 1, **kw)
    res[(es, be)] = r
esv = sorted({g[0] for g in osim.GRID}); bmax = max(g[1] for g in osim.GRID)
tag = f"{wn} h={h} hhet={hhet} lr0={lr0} D={D} S={S} seed={WS}"
for mn, t0 in modes.items():
    get = (lambda r: (r["metric"], r["se"])) if t0 is None else (lambda r, t0=t0: r["pa"][t0])
    k = min(res, key=lambda k: get(res[k])[0])
    v, se = get(res[k])
    edge = k[0] in (esv[0], esv[-1]) or k[1] == bmax
    print(f"{tag} | {arm} | {mn} | {v:.6f} ± {se:.6f} @ {k}{' EDGE' if edge else ''}", flush=True)
