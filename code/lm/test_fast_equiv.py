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

RESULTS AND AMENDMENT (2026-11-24; logs in code/results/lm/fast_equiv/):
  Run 1 (eq.log) and run 2 (eq2.log) FAILED because of the TEST, not the engine: Engine() switched TF32 back on, and the
  sketch SVD that gives A is not reproducible between calls on the GPU, so the two processes used different A.
  Fixes (made after seeing those failures): Engine(tf32=False) in the test; `ref` records the A it used and `eng` loads
  it. Bars unchanged.
  Run 3 (eq3.log, same A): G 4/4 PASS (3e-6..6e-6); steps identical 4/4; theta bar PASS 4/4 (worst 7.6e-4);
  CE bar FAIL on 2 of 4: COVER-clip seed 101 max|dCE| 1.47e-4, FedNova-clip seed 101 1.28e-4 (bar 1e-4).
  AS PREREGISTERED THE ENGINE FAILS THIS TEST.
  Control (eq4.log, mode ref2/cmp2): fedlora.py against itself with the identical A is NOT bitwise reproducible either:
  theta err up to 3.2e-4 and max|dCE| up to 4.0e-5 (seed 101, round 2, where the error jumps 10-60x in one round in the
  reference itself). The engine is 2-3x above that floor on the same runs.
  POST-HOC AMENDMENT (chosen after seeing the data, so weaker evidence): engine equivalence also requires the statistical
  check of TODOS item 1 step 3 (engine vs the recorded fedlora.py results of the same seeds, paired, over >= 10 seeds, in
  the production dtype). Until that passes the engine is "close, not verified".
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
    if mode == "cmp2":
        return compare(out, "ref2")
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
    if mode in ("ref", "ref2"):
        rec = {}                                               # A actually used (the sketch SVD is not reproducible across calls)
        cur = {"key": None}
        orig_sk = fed.set_sketch

        fixA = np.load(os.path.join(out, "..", "fast_equiv_v3", "ref.npz")) if mode == "ref2" else None

        def sk(train, rng, reach=False, orig_sk=orig_sk):
            if fixA is None:
                orig_sk(train, rng, reach=reach)
            else:
                with torch.no_grad():
                    for l in range(FL.L):
                        for j, a in enumerate(fed.A[l]):
                            a.copy_(torch.from_numpy(fixA[f"{cur['key']}_{l}_{j}"]).T.to(a.device))
            for l in range(FL.L):
                for j, a in enumerate(fed.A[l]):
                    rec[f"{cur['key']}_{l}_{j}"] = a.detach().T.contiguous().cpu().numpy()      # (in, r); widths differ per block
        fed.set_sketch = sk
        for r, s in enumerate(SEEDS):
            cur["key"] = f"A_G_{r}"
            fed.set_sketch(worlds[r][0], np.random.default_rng([s, 2]))
            for low in LOWS:
                th = [[v.to(fed.dev) for v in l] for l in th0[r]]
                gs = fed.grads(th, worlds[r][0][0], idx[r], low)
                res[f"g_{low}_{r}"] = np.concatenate([g.detach().cpu().numpy().ravel() for g in gs])
        for arm in ARMS:
            for s in SEEDS:
                cur["key"] = f"A_{arm}_{s}"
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
        eng = FF.Engine(dtype=torch.float32, tf32=False)
        refz = np.load(os.path.join(out, "ref.npz"))
        unpack = lambda key: [[torch.from_numpy(refz[f"{key}_{l}_{j}"]).to(eng.dev) for j in range(3)]      # noqa: E731
                              for l in range(FL.L)]
        A32 = [unpack(f"A_G_{r}") for r in range(len(SEEDS))]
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
            FF.sketch_A = lambda fed_, train_, seed_, reach_, arm=arm: unpack(f"A_{arm}_{seed_}")    # recorded A
            outs = FF.run_batch(eng, fed, pools, WORLD, arm, SEEDS, HP, T, 0.2, 20.0, eval_every=1, trace=trace)
            for r, s in enumerate(SEEDS):
                res[f"th_{arm}_{s}"] = np.stack([np.concatenate([th[l][j][r].ravel() for l in range(FL.L)
                                                                 for j in range(3)]) for _, th, _ in trace])
                res[f"ce_{arm}_{s}"] = np.stack([ce[r] for _, _, ce in trace])
                res[f"base_{arm}_{s}"] = np.array(outs[r]["base_pc"])
                res[f"steps_{arm}_{s}"] = np.array(outs[r]["steps"])
                print(f"eng {arm} {s}: F_pi {outs[r]['xent']:.6f}  steps {outs[r]['steps']}", flush=True)
    if mode in ("ref", "ref2"):
        res.update(rec)
    np.savez(os.path.join(out, f"{mode}.npz"), **res)
    print("saved", os.path.join(out, f"{mode}.npz"))


def compare(out, other="eng"):
    a, b = np.load(os.path.join(out, "ref.npz")), np.load(os.path.join(out, f"{other}.npz"))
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
