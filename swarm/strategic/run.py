"""run.py -- dev campaign for 12 (M0 block 8200; out-of-sample eval at 8210 with the 8200-tuned point).
usage: run.py OUTDIR [NPROC]"""
import os, sys, json
for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
from multiprocessing import Pool
import ssim, osim
from dqsim import DQWorld, MVARS

S, D = 400, 16
WORLDS = ["X", "H", "S1"]


def tune(args):
    wn, arm, ws = args
    best = None
    for es, be in osim.GRID:
        r = ssim.run(DQWorld(wn, S, ws, MVARS["sn"], h=0.6, D=D), arm, "none", 0, eta_s=es, beta=be, seed=ws + 1)
        if best is None or r["F"] < best[0]:
            best = (r["F"], es, be)
    esv = sorted({g[0] for g in osim.GRID})
    return dict(world=wn, arm=arm, seed=ws, F=best[0], es=best[1], be=best[2],
                edge=best[1] in (esv[0], esv[-1]) or best[2] == 0.9)


def ev(args):
    wn, arm, ai, att, ws, es, be = args
    r = ssim.run(DQWorld(wn, S, ws, MVARS["sn"], h=0.6, D=D), arm, att, ai, eta_s=es, beta=be, seed=ws + 1)
    r.update(world=wn, arm=arm, attacker=ai, attack=att, seed=ws, es=es, be=be)
    return r


if __name__ == "__main__":
    out = sys.argv[1]; npr = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    os.makedirs(out, exist_ok=True)
    with Pool(npr) as P:
        tj = [(w, a, 8200) for w in WORLDS for a in ssim.ARMS]
        tuned = P.map(tune, tj)
        with open(f"{out}/tune8200.jsonl", "w") as f:
            for r in tuned:
                f.write(json.dumps(r) + "\n")
        jobs = [(r["world"], r["arm"], ai, att, ws, r["es"], r["be"])
                for r in tuned for ai in (0, 3) for att in ssim.ATTACKS for ws in (8200, 8210)]
        with open(f"{out}/eval.jsonl", "w") as f:
            for r in P.imap_unordered(ev, jobs, chunksize=2):
                f.write(json.dumps(r) + "\n"); f.flush()
    print("done", flush=True)
