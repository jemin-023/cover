"""run.py -- dev campaign for 13 (M0 dev block 8300-8399): tune each (world, arm, setting) on WSEED 8300 over osim.GRID,
evaluate the tuned point out of sample on 8310 (S = 400, D = 16, T = 40).
Blocks: B no DP (SecAgg variants); C record-level noise inflation s2mult in {4, 16} (naive vs aware);
        D client-level DP, eps in {1, 3, 10, 30, 100, 1e6 (clip only)}, on the wider grid psim.GRID_D (2026-11-27);
        Z the no-training reference F(theta_0) (eta_s = 0) on the eval seed.
usage: run.py OUTDIR [NPROC]"""
import os
import sys
import json
for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "XLA_FLAGS"):
    os.environ[v] = "1" if v != "XLA_FLAGS" else "--xla_cpu_multi_thread_eigen=false"
from multiprocessing import Pool  # noqa: E402
import psim  # noqa: E402
import osim  # noqa: E402

S, D = 400, 16
WORLDS = ["X", "H", "S1"]
TS, ES = 8300, 8310


def jobs():
    J = []
    for w in WORLDS:
        for a in ("COVER", "DC", "SA-L", "SA-P", "SA-C", "SA-0"):
            J.append(("B", w, a, None, 1.0))
        for m in (4.0, 16.0):
            for a in ("COVER", "DC", "SA-X-naive", "SA-C", "SA-C-naive"):
                J.append(("C", w, a, None, m))
        for e in (1.0, 3.0, 10.0, 30.0, 100.0, 1e6):
            for a in ("COVER-DP", "SA-C-DP", "SA-C-DPn"):
                J.append(("D", w, a, e, 1.0))
        J.append(("Z", w, "NONE", None, 1.0))
    return J


def work(job):
    blk, w, a, e, m = job
    if blk == "Z":                                           # eta_s = 0: theta stays at theta_0
        r = psim.run_one(w, "COVER", 0.0, 0.0, ES, S, D)
        return dict(block=blk, world=w, arm=a, eps=e, s2mult=m, tuneF=None, es=0.0, be=0.0, edge=False,
                    F=r["metric"], se=r["se"])
    grid = psim.grid_for(e)
    best = None
    for es, be in grid:
        r = psim.run_one(w, a, es, be, TS, S, D, e, m)
        if best is None or r["metric"] < best[0]:
            best = (r["metric"], es, be)
    esv = sorted({g[0] for g in grid})
    edge = best[1] in (esv[0], esv[-1]) or best[2] == 0.9
    r = psim.run_one(w, a, best[1], best[2], ES, S, D, e, m)
    out = dict(block=blk, world=w, arm=a, eps=e, s2mult=m, tuneF=best[0], es=best[1], be=best[2], edge=edge,
               F=r["metric"], se=r["se"])
    if e is not None:
        rho = psim.rho_of_eps(e)
        out["rho"] = rho
    return out


if __name__ == "__main__":
    out = sys.argv[1]; npr = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    os.makedirs(out, exist_ok=True)
    J = jobs()
    with Pool(npr) as P, open(f"{out}/campaign.jsonl", "w") as f:
        for r in P.imap_unordered(work, J):
            f.write(json.dumps(r) + "\n"); f.flush()
    print("done", len(J))
