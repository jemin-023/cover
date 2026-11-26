"""check_eq.py -- Thm P2/P3 numerically: SecAgg COVER+DC (client-side memory, tau2 from delta sums, oracle gauge)
reproduces server-side COVER+DC (osim.make_ebdfc_p kq=0.4) to rounding; also reports the SA-L / SA-P / SA-C / SA-0
metric gaps at one fixed (eta_s, beta), and a record-level-noise sanity check (s2mult 1: SA-X-naive == SA-X).
Seed 8390 (dev block). usage: check_eq.py [S] [D]"""
import sys
import time
import numpy as np
import psim
import osim

S = int(sys.argv[1]) if len(sys.argv) > 1 else 100
D = int(sys.argv[2]) if len(sys.argv) > 2 else 16
SEED = 8390
for wn in ("X", "H", "S1"):
    for es, be in ((0.3, 0.5), (1.0, 0.0)):
        res = {}
        for arm in ("DC", "SA-X", "SA-X-naive", "SA-L", "SA-P", "SA-C", "SA-0", "COVER"):
            t0 = time.time()
            w = osim.World2(wn, S, SEED, h=0.6, D=D)
            rule, corr = psim.build(arm, wn, None, 1.0, SEED, S, D, w)
            out = osim.run(w, rule, corr=corr, eta_s=es, beta=be, seed=SEED + 1, pa_t0=(0,))
            res[arm] = (out["metric"], out["state"], time.time() - t0)
        a, b = res["DC"][1], res["SA-X"][1]
        ddh = float(np.abs(a["dh"] - b["dh"]).max() / max(np.abs(a["dh"]).max(), 1e-300))
        dla = float(np.abs(a["lam"] - b["lam"]).max())
        dm = abs(res["DC"][0] - res["SA-X"][0]) / res["DC"][0]
        dn = abs(res["SA-X-naive"][0] - res["SA-X"][0]) / res["DC"][0]
        print(f"{wn} es={es} be={be}: DC {res['DC'][0]:.6g}  SA-X rel.diff metric {dm:.2e}  dh {ddh:.2e}  lam {dla:.2e}"
              f"  naive(s2mult=1) {dn:.2e}")
        print("   ratios to DC: " + "  ".join(f"{k} {v[0] / res['DC'][0]:.4f}" for k, v in res.items()
                                             if k not in ("DC",)) + f"   (DC run {res['DC'][2]:.1f}s)", flush=True)
print("calib X:", psim.calibrate("X", SEED, S, D))
for eps in (1, 3, 10, 30):
    print(f"eps {eps}: rho {psim.rho_of_eps(eps):.4g}  check eps {psim.eps_of_rho(psim.rho_of_eps(eps)):.4g}")
