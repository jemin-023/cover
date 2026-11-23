"""Equivalence of fedlora_fast.py (batched engine) with fedlora.py (reference), fp32 with TF32 OFF on both sides.
The reference and the engine run in SEPARATE processes (a 4 GB card cannot hold both); each dumps an npz, `cmp` compares.

    .venv-lm/bin/python code/lm/test_fast_equiv.py ref   [outdir]     # reference: fedlora.Fed / fedlora.run
    .venv-lm/bin/python code/lm/test_fast_equiv.py eng   [outdir]     # engine:    fedlora_fast.Engine / run_batch
    .venv-lm/bin/python code/lm/test_fast_equiv.py cmp   [outdir]

ACCEPTANCE (fixed BEFORE the first run, 2026-11-23):
  G (one minibatch, random theta, R = 2 seeds, lowest = 0 and lowest = 10):
      per-run relative L2 error of the B-gradient  ||g_eng - g_ref|| / ||g_ref||  < 1e-4.
  S (T = 2 rounds, world X, arms COVER-clip and FedNova-clip, hp (1.0, 0.5), seeds 100, 101, one batch of R = 2):
      the per-client step counts are IDENTICAL;
      per-round relative theta error ||th_eng - th_ref|| / ||th_ref|| < 1e-3 for every run and round;
      per-client |CE_eng - CE_ref| < 1e-4 at every evaluation.
Dev seeds 100/101 are the tuning seeds: this is an engine test, not a confirmatory run.
"""
import os
import sys
import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fedlora as FL                                                          # noqa: E402

SEEDS, T, HP, ARMS, WORLD = [100, 101], 2, (1.0, 0.5), ["COVER-clip", "FedNova-clip"], "X"
LOWS = [0, FL.L - FL.TOP_K]
flat = lambda th: np.concatenate([v.detach().cpu().numpy().ravel() for l in th for v in l])     # noqa: E731


def rand_theta(seed):
    g = torch.Generator().manual_seed(seed + 1000)
    return [[0.02 * torch.randn(o, FL.R, generator=g) for o in (3 * 768, 768, 768)] for _ in range(FL.L)]


def main():
    mode = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(FL.RES, "fast_equiv")
    os.makedirs(out, exist_ok=True)
    if mode == "cmp":
        return compare(out)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    pools = FL.load_pools()
    fed = FL.Fed(amp=False, compile_model=False)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    res = {}
    th0 = [rand_theta(s) for s in SEEDS]                 # (out, r) per run, random B
    worlds = [FL.make_world(pools, FL.WORLDS[WORLD], s) for s in SEEDS]
    idx = [np.random.default_rng([s, 99]).integers(0, len(w[0][0]), FL.BATCH) for s, w in zip(SEEDS, worlds)]
    if mode == "ref":
        for r, s in enumerate(SEEDS):
            fed.set_sketch(worlds[r][0], np.random.default_rng([s, 2]))
            for low in LOWS:
                th = [[v.to(fed.dev) for v in l] for l in th0[r]]
                gs = fed.grads(th, worlds[r][0][0], idx[r], low)
                res[f"g_{low}_{r}"] = np.concatenate([g.detach().cpu().numpy().ravel() for g in gs])
        for arm in ARMS:
            for s in SEEDS:
                calls = []
                orig = fed.evaluate

                def wrapped(theta, test, orig=orig, calls=calls):
                    ce, acc = orig(theta, test)
                    calls.append((flat(theta), np.array(ce)))
                    return ce, acc
                fed.evaluate = wrapped
                r = FL.run(fed, pools, WORLD, arm, s, HP, T, 0.2, 20.0, eval_every=1)
                fed.evaluate = orig
                res[f"th_{arm}_{s}"] = np.stack([c[0] for c in calls[1:]])        # calls[0] = start point (zeros)
                res[f"ce_{arm}_{s}"] = np.stack([c[1] for c in calls[1:]])
                res[f"base_{arm}_{s}"] = np.array(r["base_pc"])
                res[f"steps_{arm}_{s}"] = np.array(r["steps"])
                print(f"ref {arm} {s}: F_pi {r['xent']:.6f}  steps {r['steps']}", flush=True)
    else:
        import fedlora_fast as FF
        eng = FF.Engine(dtype=torch.float32)
        A32 = []
        for r, s in enumerate(SEEDS):
            fed.set_sketch(worlds[r][0], np.random.default_rng([s, 2]))
            A32.append([[a.detach().T.contiguous().clone() for a in fed.A[l]] for l in range(FL.L)])
        Aall = [[torch.stack([A32[r][l][j] for r in range(len(SEEDS))]) for j in range(3)] for l in range(FL.L)]
        Th = [[torch.stack([th0[r][l][j] for r in range(len(SEEDS))]).to(eng.dev) for j in range(3)]
              for l in range(FL.L)]
        ids = torch.from_numpy(np.stack([worlds[r][0][0][idx[r]] for r in range(len(SEEDS))]).astype(np.int64))
        for low in LOWS:
            gs = eng.grads(Th, Aall, ids.to(eng.dev), low)
            for r in range(len(SEEDS)):
                res[f"g_{low}_{r}"] = np.concatenate([g[r].detach().cpu().numpy().ravel() for g in gs])
        for arm in ARMS:
            trace = []
            outs = FF.run_batch(eng, fed, pools, WORLD, arm, SEEDS, HP, T, 0.2, 20.0, eval_every=1, trace=trace)
            for r, s in enumerate(SEEDS):
                res[f"th_{arm}_{s}"] = np.stack([np.concatenate([th[l][j][r].ravel() for l in range(FL.L)
                                                                 for j in range(3)]) for _, th, _ in trace])
                res[f"ce_{arm}_{s}"] = np.stack([ce[r] for _, _, ce in trace])
                res[f"base_{arm}_{s}"] = np.array(outs[r]["base_pc"])
                res[f"steps_{arm}_{s}"] = np.array(outs[r]["steps"])
                print(f"eng {arm} {s}: F_pi {outs[r]['xent']:.6f}  steps {outs[r]['steps']}", flush=True)
    np.savez(os.path.join(out, f"{mode}.npz"), **res)
    print("saved", os.path.join(out, f"{mode}.npz"))


def compare(out):
    a, b = np.load(os.path.join(out, "ref.npz")), np.load(os.path.join(out, "eng.npz"))
    ok = True
    for r in range(len(SEEDS)):
        for low in LOWS:
            ga, gb = a[f"g_{low}_{r}"], b[f"g_{low}_{r}"]
            err = np.linalg.norm(gb - ga) / np.linalg.norm(ga)
            good = err < 1e-4
            ok &= good
            print(f"G  run {r} low {low:2d}: rel err {err:.2e}  |g_ref| {np.linalg.norm(ga):.3e}  {'PASS' if good else 'FAIL'}")
    for arm in ARMS:
        for s in SEEDS:
            same = np.array_equal(a[f"steps_{arm}_{s}"], b[f"steps_{arm}_{s}"])
            ta, tb = a[f"th_{arm}_{s}"], b[f"th_{arm}_{s}"]
            terr = [np.linalg.norm(tb[i] - ta[i]) / max(np.linalg.norm(ta[i]), 1e-30) for i in range(len(ta))]
            cerr = np.abs(a[f"ce_{arm}_{s}"] - b[f"ce_{arm}_{s}"]).max()
            b0 = np.abs(a[f"base_{arm}_{s}"] - b[f"base_{arm}_{s}"]).max()
            good = same and max(terr) < 1e-3 and cerr < 1e-4
            ok &= good
            print(f"S  {arm:12s} seed {s}: steps equal {same}  theta rel err per round {['%.1e' % e for e in terr]}"
                  f"  max|dCE| {cerr:.2e}  (start CE diff {b0:.1e})  {'PASS' if good else 'FAIL'}")
    print("ALL PASS" if ok else "SOME FAIL")


if __name__ == "__main__":
    main()
