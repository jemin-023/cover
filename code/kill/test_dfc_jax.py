"""Equivalence test of dfc_jax.py against dfc_smallnet.run (float64, CPU).
usage: JAX_PLATFORMS=cpu DFC_JAX_X64=1 python test_dfc_jax.py [--worlds S2,L] [--arms FedNova,COVER] [--seeds 100,101,102]
                                                        [--hps 1.0:0.0,0.3:0.5] [--cache REF.pkl] [--procs 2]
Prints per run: max |dxent| of the reported (last-4-eval) xent, the first round where max|dS| > 1e-8 (state at the start
of the round), |dS| at the end, max |dxent| over all 40 evals; and the number of runs agreeing to 1e-6."""
import os
import sys
import time
import pickle
import argparse
os.environ.setdefault("DFC_JAX_X64", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import dfc_smallnet as ref  # noqa: E402
import smallnet as sm  # noqa: E402


def numpy_ref(args):
    """dfc_smallnet.run plus per-round S snapshots (state at the start of every round with participants)
    and every xent evaluation (order: per eval, plain clients 0-4, then PP2 clients 0-4)."""
    world, arm, seed, hp = args
    snaps, xs = [], []
    o_local, o_xent = ref.local, sm.xent

    def local_w(core, S, *a, **kw):
        snaps.append([s.copy() for s in S])
        return o_local(core, S, *a, **kw)

    def xent_w(*a):
        v = o_xent(*a)
        xs.append(v)
        return v
    ref.local, sm.xent = local_w, xent_w
    try:
        with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            out = ref.run(world, arm, seed, hp)
    finally:
        ref.local, sm.xent = o_local, o_xent
    uniq = []
    for s in snaps:
        if not uniq or any(not np.array_equal(a, b) for a, b in zip(s, uniq[-1])):
            uniq.append(s)
    return args, out, [np.stack(u) for u in uniq], np.array(xs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--worlds", default="S2,L")
    ap.add_argument("--arms", default="FedNova,COVER")
    ap.add_argument("--seeds", default="100,101,102")
    ap.add_argument("--hps", default="1.0:0.0,0.3:0.5")
    ap.add_argument("--cache", default=None)
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    worlds, arms = a.worlds.split(","), a.arms.split(",")
    seeds = [int(x) for x in a.seeds.split(",")]
    hps = [("mom", float(x.split(":")[0]), float(x.split(":")[1])) for x in a.hps.split(",")]
    jobs = [(w, ar, sd, hp) for w in worlds for ar in arms for sd in seeds for hp in hps]
    refs = {}
    if a.cache and os.path.exists(a.cache):
        refs = pickle.load(open(a.cache, "rb"))
    todo = [j for j in jobs if j not in refs]
    if todo:
        from multiprocessing import Pool
        t0 = time.time()
        with Pool(a.procs) as pool:
            for args, out, S, xs in pool.imap_unordered(numpy_ref, todo):
                refs[args] = (out, S, xs)
        print(f"numpy reference: {len(todo)} runs in {time.time() - t0:.0f}s ({(time.time() - t0) / len(todo) * a.procs:.1f} s/run/core)", flush=True)
        if a.cache:
            pickle.dump(refs, open(a.cache, "wb"))
    import dfc_jax as dj
    nagree, n, maxdx = 0, 0, 0.0
    for w in worlds:
        js = [(ar, hp) for ar in arms for hp in hps]
        t0 = time.time()
        res, raw = dj.run_batch(w, js, seeds, dtype="float64", trace=True, eval_all=True, raw=True, procs=a.procs)
        print(f"jax {w}: {len(js) * len(seeds)} runs (incl. compile) {time.time() - t0:.1f}s", flush=True)
        for ar, hp in js:
            for sd in seeds:
                out, Sref, xs = refs[(w, ar, sd, hp)]
                rj = raw[(ar, hp, sd)]
                for d in dj.DEPLOYS:
                    a_, b_ = out[d], res[(ar, hp, sd)][d]
                    if a_ is None or b_ is None:
                        print(f"  {w} {ar} s{sd} {hp[1:]} {d}: ref {a_ is None and 'None' or 'ok'} jax {b_ is None and 'None' or 'ok'}")
                        continue
                    dx = abs(a_["xent"] - b_["xent"])
                    maxdx = max(maxdx, dx)
                    if d == "plain":
                        n += 1
                        nagree += dx < 1e-6
                    if d != "plain":
                        continue
                    SJ = np.concatenate([np.zeros((1,) + rj["S"].shape[1:]), rj["S"][:-1]])   # state at the start of round t
                    nr = min(len(Sref), len(SJ))
                    dS = np.array([np.abs(Sref[i] - SJ[i]).max() for i in range(nr)])
                    first = int(np.argmax(dS > 1e-8)) if (dS > 1e-8).any() else -1
                    xj = rj["ev"][:, :, :, 1].reshape(-1)
                    dxall = np.abs(xj - xs).max() if len(xs) == len(xj) else float("nan")
                    print(f"  {w:2s} {ar:8s} s{sd} hp {hp[1]}/{hp[2]}: |dxent| plain {dx:.2e} pp2 "
                          f"{abs(out['PP2']['xent'] - res[(ar, hp, sd)]['PP2']['xent']) if out['PP2'] and res[(ar, hp, sd)]['PP2'] else float('nan'):.2e}"
                          f"  dS@10/30/50/70 {dS[10]:.1e}/{dS[30]:.1e}/{dS[50]:.1e}/{dS[70]:.1e}  first round dS>1e-8: {first}  max dS {dS.max():.2e} (end {dS[-1]:.2e}; {len(Sref)} snaps)  max|dxent| all evals {dxall:.2e}")
    print(f"\nplain runs agreeing to 1e-6 in final xent: {nagree}/{n}; max |dxent| {maxdx:.3e}")


if __name__ == "__main__":
    main()
