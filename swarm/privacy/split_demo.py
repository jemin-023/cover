"""split_demo.py -- is the SA-C-DP vs COVER-DP gap (doc 13 sec. 5, block D) the zCDP budget split? (2026-11-27, M0 dev)
COVER-DP-0.6 = COVER-DP whose y-sum gets only the y share FRAC['y'] = 0.6 of rho (as SA-C-DP's y-sum does): noise std
x 1/sqrt(0.6). Tuned on 8300 over psim.GRID_D, evaluated on 8310 (S = 400, D = 16). usage: split_demo.py [NPROC]"""
import os
import sys
import math
for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
from multiprocessing import Pool  # noqa: E402
import numpy as np  # noqa: E402
import psim  # noqa: E402
import osim  # noqa: E402

S, D, TS, ES = 400, 16, 8300, 8310


def run(wn, es, be, seed, eps, share):
    w = osim.World2(wn, S, seed, h=0.6, D=D)
    cal = psim.calibrate(wn, psim.CALIB_SEED, S, D)
    rho_r = psim.rho_of_eps(eps) / psim.T_ROUNDS
    sy = 2 * 0.2 * cal["Cy"] / math.sqrt(2 * share * rho_r)
    rule, corr = psim.make_cover_dp(dict(sy=sy, Cy=cal["Cy"], rng=np.random.default_rng([seed, 11])))
    return osim.run(w, rule, corr=corr, eta_s=es, beta=be, seed=seed + 1, pa_t0=(0,))["metric"]


def job(a):
    wn, eps = a
    best = min((run(wn, es, be, TS, eps, psim.FRAC["y"]), es, be) for es, be in psim.GRID_D)
    return wn, eps, best[1], best[2], run(wn, best[1], best[2], ES, eps, psim.FRAC["y"])


if __name__ == "__main__":
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 6) as P:
        for wn, eps, es, be, F in P.imap(job, [(w, e) for w in ("X", "H", "S1") for e in (100.0, 30.0, 10.0)]):
            print(f"{wn} eps {eps:g}: COVER-DP-0.6 F {F:.5f} at (es {es:g}, be {be:g})", flush=True)
