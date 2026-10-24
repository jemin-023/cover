"""Shared evaluation harness for the fixed protocol (NEXT_SESSION_PROMPT.md): every arm's server optimizer is tuned on
held-out seeds 100-102 (mean uniform xent), then evaluated on 10 paired seeds; paired differences against a reference.

Worlds: S2 default (client 4 = small unique domain) · REV reversed compute · S1 IID · O client 4 offline rounds 60-110
· L client 4 leaves for good at round 15. New arms register in ARMS (a builder returning e6b kwargs) before main().
Metrics per run: per-client acc (mean of the last 4 evals), mean, worst, mixt (data-weighted), xent (uniform, = F_pi),
jitter, c4 acc/xent (the departed or offline client), outage drop (c4 pre-outage mean − min during the outage).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import json
from multiprocessing import Pool
import numpy as np
import smallnet as sm
from plan_check import cap_weights

D0 = dict(SPEC=list(sm.SPEC), TAU=sm.TAU.copy(), LOWEST=list(sm.LOWEST), AVAIL=sm.AVAIL.copy(),
          MIDDROP=sm.MIDDROP.copy(), local_core=sm.local_core)
WORLDS = {"S2": {}, "REV": dict(rev=True), "S1": dict(iid=True),
          "O": dict(outage=(60, 110)), "L": dict(depart=(4, 15)),
          "M": dict(membound=(4,))}            # S2, but client 4 is memory-bound: it cannot run full-depth steps
MEMBOUND = set()                               # clients that cannot backprop below their LOWEST (set by setup)
TUNE_SEEDS = (100, 101, 102)
MOM_GRID = [("mom", 1.0, 0.0)] + [("mom", lr, b) for b in (0.5, 0.9) for lr in (0.1, 0.3, 1.0)]
ADAM_GRID = [("adam", lr, None) for lr in (0.003, 0.01, 0.03, 0.1, 0.3)]
KEYS = ("mean", "worst", "mixt", "xent", "jitter", "c4", "c4x", "odrop")
SIGN = dict(mean=1, worst=1, mixt=1, xent=-1, jitter=-1, c4=1, c4x=-1, odrop=-1)   # +1: larger is better


def setup(world):
    global MEMBOUND
    w = WORLDS[world]
    MEMBOUND = set(w.get("membound", ()))
    sm.SPEC = [0.0] * sm.K if w.get("iid") else list(D0["SPEC"])
    rev = w.get("rev", False)
    sm.TAU = D0["TAU"][::-1].copy() if rev else D0["TAU"].copy()
    sm.LOWEST = D0["LOWEST"][::-1] if rev else list(D0["LOWEST"])
    sm.AVAIL = D0["AVAIL"][::-1].copy() if rev else D0["AVAIL"].copy()
    sm.MIDDROP = D0["MIDDROP"][::-1].copy() if rev else D0["MIDDROP"].copy()
    sm.local_core = D0["local_core"]
    return w.get("outage"), w.get("depart")


def pis():
    return {"unif": np.full(sm.K, 1 / sm.K), "data": sm.N_FRAC.copy(), "cap": cap_weights(sm.N_FRAC, 1.5)}


# name -> (grid, builder); builder() -> dict(method=..., pi=..., plugin=None, alloc=None), called after setup(world)
ARMS = {
    "FedAvg-n":  (MOM_GRID, lambda: dict(method="FedAvg-n", pi="data")),
    "FedAdam":   (ADAM_GRID, lambda: dict(method="FedAvg-n", pi="data")),
    "A5":        (MOM_GRID + ADAM_GRID, lambda: dict(method="FedNova-pi", pi="cap")),
    "FedNova":   (MOM_GRID + ADAM_GRID, lambda: dict(method="FedNova-pi", pi="unif")),
    "MIFA":      (MOM_GRID + ADAM_GRID, lambda: dict(method="MIFA-pi", pi="unif")),
    "CHORUS":    (MOM_GRID, lambda: dict(method="CHORUS", pi="unif")),
}


def run(world, arm, seed, hp, T=200):
    outage, depart = setup(world)
    spec = ARMS[arm][1]()
    sm.PI = pis()[spec["pi"]]
    kind, lr, mom = hp
    kw = dict(server_lr=None if (kind == "mom" and lr == 1.0 and mom == 0.0) else lr,
              server_mom=mom if kind == "mom" else None, plugin=spec.get("plugin"), alloc=spec.get("alloc"))
    if kw["server_lr"] is None:
        kw["server_mom"] = None
    try:
        with np.errstate(over="ignore", invalid="ignore"):
            hist, _ = sm.e6b(spec["method"], seed, T, outage, depart, **kw)
    except (FloatingPointError, np.linalg.LinAlgError, ValueError):
        return None
    ts = np.array([h[0] for h in hist])
    acc = np.array([h[1] for h in hist])
    xs = np.array([h[2] for h in hist])
    if not np.all(np.isfinite(xs[-4:])):
        return None
    pc = acc[-4:].mean(0)
    odrop = np.nan
    if outage:
        pre = acc[(ts < outage[0]) & (ts >= outage[0] - 15), 4].mean()
        odrop = pre - acc[(ts >= outage[0]) & (ts < outage[1]), 4].min()
    return dict(pc=pc.tolist(), pcx=xs[-4:].mean(0).tolist(), mean=pc.mean(), worst=pc.min(), mixt=pc @ sm.N_FRAC,
                xent=xs[-4:].mean(), jitter=xs[-4:].mean(1).std(), c4=pc[4], c4x=xs[-4:, 4].mean(), odrop=odrop)


def _job(a):
    return a, run(*a)


def main(arms, worlds, ref="FedNova", seeds=10, T=200, out=None, tag="", procs=None, seed0=0):
    """Tune every arm's server optimizer per world on TUNE_SEEDS, evaluate on seeds seed0..seed0+seeds-1, print paired
    diffs vs ref (results are keyed by seed index 0..seeds-1)."""
    arms = list(dict.fromkeys(list(arms) + [ref]))
    with Pool(procs or os.cpu_count()) as pool:
        tune = [(w, a, sd, hp, T) for w in worlds for a in arms for hp in ARMS[a][0] for sd in TUNE_SEEDS]
        sc = {}
        for (w, a, sd, hp, _), r in pool.imap_unordered(_job, tune):
            sc.setdefault((w, a, hp), []).append(np.inf if r is None else r["xent"])
        best = {}
        print(f"tuning {tag} (mean uniform xent on held-out seeds {TUNE_SEEDS}):", flush=True)
        for w in worlds:
            for a in arms:
                s = {hp: np.mean(sc[(w, a, hp)]) for hp in ARMS[a][0]}
                best[(w, a)] = min(s, key=s.get)
                top = sorted(s.items(), key=lambda kv: kv[1])[:3]
                print(f"  {w:4s} {a:24s} -> {best[(w, a)]}  (top3: " +
                      ", ".join(f"{hp[0]} {hp[1]}/{hp[2]}: {v:.4f}" for hp, v in top) + ")", flush=True)
        ev = [(w, a, seed0 + sd, best[(w, a)], T) for w in worlds for a in arms for sd in range(seeds)]
        res = {}
        for (w, a, sd, _, _), r in pool.imap_unordered(_job, ev):
            res[(w, a, sd - seed0)] = r
    report(res, arms, worlds, ref, seeds)
    if out:
        with open(out, "w") as f:
            json.dump({"best": {f"{w}|{a}": list(hp) for (w, a), hp in best.items()},
                       "runs": [dict(world=w, arm=a, seed=sd, **(r or {})) for (w, a, sd), r in res.items()]}, f)
    return res, best


def report(res, arms, worlds, ref, seeds):
    for w in worlds:
        print(f"\n=== world {w}: {seeds} paired seeds ===")
        print(f"{'arm':24s} " + " ".join(f"{k:>7s}" for k in KEYS) + "   per-client acc")
        for a in arms:
            R = [res[(w, a, sd)] for sd in range(seeds) if res.get((w, a, sd))]
            if not R:
                print(f"{a:24s} all diverged")
                continue
            print(f"{a:24s} " + " ".join(f"{np.nanmean([r[k] for r in R]):7.4f}" for k in KEYS) + "   [" +
                  ", ".join(f"{x:.3f}" for x in np.mean([r['pc'] for r in R], 0)) + "]" +
                  (f"  ({seeds - len(R)} diverged)" if len(R) < seeds else ""))
        print(f"paired vs {ref} (mean diff ± sd; seeds where the arm is better):")
        for a in arms:
            if a == ref:
                continue
            line = f"  {a:22s}"
            for k in KEYS:
                d = [res[(w, a, sd)][k] - res[(w, ref, sd)][k] for sd in range(seeds)
                     if res.get((w, a, sd)) and res.get((w, ref, sd)) and np.isfinite(res[(w, a, sd)][k])]
                if d:
                    line += f"  {k} {np.mean(d):+.4f}±{np.std(d):.4f} ({sum(SIGN[k] * x > 0 for x in d)}/{len(d)})"
            print(line)
