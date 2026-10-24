"""E17: local SGD + server Adam (FedOpt-style) — does CHORUS keep its edge in a realistic optimizer setup?

Three optimizer setups on the same worlds:
  sgd/sgd    local SGD, plain server step (E14)
  sgd/adam   local SGD, server Adam on each method's pseudo-gradient   <- the proposed fix for E15
  adam/sgd   local Adam (state reset each round), plain server step (E15)
Server Adam lr is tuned per arm on held-out seeds (100-102, by mean uniform xent); evaluation on seeds 0..N-1.
Paired differences use the same seed (same world, availability schedule and crashes) for both arms.
Runs in parallel, one BLAS thread per process.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import argparse
import json
from multiprocessing import Pool
import numpy as np
import smallnet as sm
import adam_check
from plan_check import cap_weights

DEFAULTS = dict(SPEC=list(sm.SPEC), TAU=sm.TAU.copy(), LOWEST=list(sm.LOWEST), AVAIL=sm.AVAIL.copy(),
                MIDDROP=sm.MIDDROP.copy(), local_core=sm.local_core)
LRS = (0.03, 0.1, 0.3, 1.0)
TUNE_SEEDS = (100, 101, 102)

#        label               method        pi      setup
ARMS = [("FedAvg-n",         "FedAvg-n",   "data", "sgd/sgd"),
        ("FedAdam (FedAvg-n)", "FedAvg-n", "data", "sgd/adam"),
        ("A5 cap+stepnorm",  "FedNova-pi", "cap",  "sgd/sgd"),
        ("A5 cap+stepnorm",  "FedNova-pi", "cap",  "sgd/adam"),
        ("FedNova-unif",     "FedNova-pi", "unif", "sgd/sgd"),
        ("FedNova-unif",     "FedNova-pi", "unif", "sgd/adam"),
        ("FedNova-unif",     "FedNova-pi", "unif", "adam/sgd"),
        ("CHORUS pi=unif",   "CHORUS",     "unif", "sgd/sgd"),
        ("CHORUS pi=unif",   "CHORUS",     "unif", "sgd/adam"),
        ("CHORUS pi=unif",   "CHORUS",     "unif", "adam/sgd"),
        ("CHORUS pi=cap",    "CHORUS",     "cap",  "sgd/sgd"),
        ("CHORUS pi=cap",    "CHORUS",     "cap",  "sgd/adam")]
PAIRS = [("CHORUS pi=cap", "A5 cap+stepnorm"), ("CHORUS pi=unif", "FedNova-unif"),
         ("CHORUS pi=unif", "FedAdam (FedAvg-n)")]


def setup(world):
    sm.SPEC = DEFAULTS["SPEC"] if world != "S1" else [0.0] * 5
    rev = world == "REV"
    sm.TAU = DEFAULTS["TAU"][::-1].copy() if rev else DEFAULTS["TAU"].copy()
    sm.LOWEST = DEFAULTS["LOWEST"][::-1] if rev else list(DEFAULTS["LOWEST"])
    sm.AVAIL = DEFAULTS["AVAIL"][::-1].copy() if rev else DEFAULTS["AVAIL"].copy()
    sm.MIDDROP = DEFAULTS["MIDDROP"][::-1].copy() if rev else DEFAULTS["MIDDROP"].copy()


def job(args):
    world, method, pi, setup_, seed, server_lr, T = args
    setup(world)
    sm.PI = {"unif": np.full(sm.K, 1 / sm.K), "data": sm.N_FRAC.copy(),
             "cap": cap_weights(sm.N_FRAC, 1.5)}[pi]
    sm.local_core = adam_check.local_adam if setup_.startswith("adam") else DEFAULTS["local_core"]
    server_lr, server_mom = server_lr if isinstance(server_lr, tuple) else (server_lr, None)
    try:
        hist, _ = sm.e6b(method, seed, T, None, server_lr=server_lr, server_mom=server_mom)
    except (FloatingPointError, np.linalg.LinAlgError, ValueError):
        return args, None
    acc = np.array([h[1] for h in hist])[-4:]
    xs = np.array([h[2] for h in hist])[-4:]
    pc = acc.mean(0)
    if not np.all(np.isfinite(xs)):
        return args, None
    return args, dict(pc=pc, mean=pc.mean(), worst=pc.min(), mixt=pc @ sm.N_FRAC,
                      xent=xs.mean(), jitter=xs.mean(1).std())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--worlds", default="S2,REV")
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--T", type=int, default=200)
    ap.add_argument("--lrs", default=",".join(map(str, LRS)))
    ap.add_argument("--out", default="results/server_adam_e17.json")
    a = ap.parse_args()
    worlds = a.worlds.split(",")
    lrs = tuple(float(x) for x in a.lrs.split(","))
    with Pool(os.cpu_count()) as pool:
        # 1) tune the server lr per (world, arm) on held-out seeds
        tune = [(w, m, p, s, sd, lr, a.T) for w in worlds for (_, m, p, s) in ARMS if s == "sgd/adam"
                for lr in lrs for sd in TUNE_SEEDS]
        tres = {}
        for args, r in pool.imap_unordered(job, tune):
            tres.setdefault(args[:4] + (args[5],), []).append(np.inf if r is None else r["xent"])
        best = {}
        print("server-Adam lr tuning (mean uniform xent on held-out seeds 100-102):")
        for w in worlds:
            for (lab, m, p, s) in ARMS:
                if s != "sgd/adam":
                    continue
                scores = {lr: np.mean(tres[(w, m, p, s, lr)]) for lr in lrs}
                best[(w, lab)] = min(scores, key=scores.get)
                print(f"  {w:4s} {lab:20s} " + "  ".join(f"lr {lr}: {v:.4f}" for lr, v in scores.items())
                      + f"  -> {best[(w, lab)]}" + ("  (EDGE OF GRID)" if best[(w, lab)] in (lrs[0], lrs[-1]) else ""))
        # 2) evaluate on fresh seeds
        ev = [(w, m, p, s, sd, best.get((w, lab)) if s == "sgd/adam" else None, a.T)
              for w in worlds for (lab, m, p, s) in ARMS for sd in range(a.seeds)]
        res = {}
        for args, r in pool.imap_unordered(job, ev):
            res[(args[0], args[1], args[2], args[3], args[4])] = r
    with open(a.out, "w") as f:
        json.dump({"best_lr": {"|".join(k): v for k, v in best.items()},
                   "runs": [dict(world=k[0], method=k[1], pi=k[2], setup=k[3], seed=k[4],
                                 **({} if r is None else {q: (r[q].tolist() if q == "pc" else float(r[q]))
                                                          for q in r})) for k, r in res.items()]}, f)
    keys = ("mean", "worst", "mixt", "xent", "jitter")
    for w in worlds:
        print(f"\n=== world {w}: {a.seeds} seeds, T={a.T} (local/server optimizer) ===")
        print(f"{'arm':20s} {'setup':9s} {'mean':>6s} {'worst':>6s} {'mixt':>6s} {'xent_u':>7s} {'jitter':>7s}"
              f"  {'worst sd':>8s}   per-client acc")
        for (lab, m, p, s) in ARMS:
            R = [res[(w, m, p, s, sd)] for sd in range(a.seeds)]
            bad = sum(r is None for r in R)
            R = [r for r in R if r is not None]
            v = {k: np.mean([r[k] for r in R]) for k in keys}
            print(f"{lab:20s} {s:9s} {v['mean']:6.3f} {v['worst']:6.3f} {v['mixt']:6.3f} {v['xent']:7.4f} "
                  f"{v['jitter']:7.4f}  {np.std([r['worst'] for r in R]):8.3f}   ["
                  + ", ".join(f"{x:.3f}" for x in np.mean([r['pc'] for r in R], 0)) + "]"
                  + (f"  ({bad} diverged)" if bad else ""))
        print(f"\npaired differences, same seed (mean ± sd over seeds; wins = seeds where the first arm is better)")
        lookup = {(lab, s): (m, p) for (lab, m, p, s) in ARMS}
        same = [((x, s), (y, "sgd/adam" if y.startswith("FedAdam") else s))
                for s in ("sgd/sgd", "sgd/adam", "adam/sgd") for x, y in PAIRS
                if not y.startswith("FedAdam") or s == "sgd/adam"]
        cross = [(("CHORUS pi=unif", "sgd/sgd"), ("FedNova-unif", "sgd/adam")),
                 (("CHORUS pi=cap", "sgd/sgd"), ("A5 cap+stepnorm", "sgd/adam")),
                 (("CHORUS pi=unif", "sgd/sgd"), ("FedAdam (FedAvg-n)", "sgd/adam")),
                 (("CHORUS pi=unif", "sgd/sgd"), ("CHORUS pi=unif", "sgd/adam"))]
        for title, pairs in (("same optimizer setup", same), ("each arm in its own setup", cross)):
            print(f" {title}:")
            for (x, sx), (y, sy) in pairs:
                if (x, sx) not in lookup or (y, sy) not in lookup:
                    continue
                (mx, px), (my, py) = lookup[(x, sx)], lookup[(y, sy)]
                line = f"  {x} [{sx}] − {y} [{sy}]:"
                for k, sign in (("worst", 1), ("mixt", 1), ("xent", -1), ("jitter", -1)):
                    d = [res[(w, mx, px, sx, sd)][k] - res[(w, my, py, sy, sd)][k] for sd in range(a.seeds)
                         if res[(w, mx, px, sx, sd)] is not None and res[(w, my, py, sy, sd)] is not None]
                    wins = sum(sign * di > 0 for di in d)
                    line += f"  {k} {np.mean(d):+.4f}±{np.std(d):.4f} ({wins}/{len(d)})"
                print(line)


if __name__ == "__main__":
    main()
