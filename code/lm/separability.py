"""Diagnostic D2 (exploratory): is GPT-2 client heterogeneity block-separable, as Thm 7.1s assumes?

Thm 7.1s needs each client's deviation to split into independent lower- and top-layer parts. Then a client's top-layer
gradient offset carries no information about its lower-layer offset (Sigma_bt = 0). This script tests that at the
start point (B = 0, the seed's FFA sketch), world X (client k = domain k), by splitting every client's training data
into SHARDS pseudo-clients and asking whether a pseudo-client's top-layer offset (layers 10-11) predicts its
lower-layer offset (layers 0-9), by kernel ridge regression across pseudo-clients:
  within   hold out one shard, fit on the other 19 (its own domain stays in the fit): population predictability
  new      hold out a whole domain (its 4 shards), fit on the 16 others: can the server borrow for a unique domain?
x comes from one half of each shard's minibatches and z from the other half, so minibatch noise does not correlate them.
err = |z_hat - z|^2 / |z - zbar_fit|^2 (1 = no better than predicting the fit mean); err_sig removes the estimated
minibatch-noise trace of z from both terms. Ridge lambda (units: mean diagonal of the Gram matrix) from inner
leave-one-out on the fitting set, plus the whole grid. CPU, one thread; no training run is touched.
Run from the project root: python code/lm/separability.py [--seed 60] -> code/results/lm/separability.{jsonl,txt}
"""
import os
import sys
import json
import argparse
import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fedlora as fl                                    # noqa: E402

SHARDS, NB_HALF = 4, 3                                  # 4 pseudo-clients per client; 3 minibatches per half
LAMS = [1e-3, 1e-2, 1e-1, 1.0, 10.0]
LOW = fl.L - fl.TOP_K                                   # layers 0..LOW-1 lower, LOW..11 top


def shard_grads(fed, train, seed, theta=None):
    """Per pseudo-client: half-A and half-B mean B-gradients (flattened lower / top) and half-B noise trace."""
    rng = np.random.default_rng([seed, 11])
    theta = fed.zeros() if theta is None else theta
    rows = []
    for k in range(fl.K):
        perm = rng.permutation(len(train[k]))
        for j, part in enumerate(np.array_split(perm, SHARDS)):
            pick = rng.permutation(part)[: 2 * NB_HALF * fl.BATCH].reshape(2, NB_HALF, fl.BATCH)
            halves = []
            for h in range(2):
                gs = []
                for idx in pick[h]:
                    g = fed.grads(theta, train[k], idx, 0)
                    gs.append(torch.cat([t.flatten() for t in g]).double().numpy())
                halves.append(np.stack(gs))
            off = np.cumsum([0] + [sum(b.numel() for b in fed.B[l]) for l in range(fl.L)])
            cut = off[LOW]
            gB = halves[1]
            noise_low = float(gB[:, :cut].var(0, ddof=1).sum() / NB_HALF)
            rows.append(dict(client=k, shard=j, xA=halves[0].mean(0)[cut:], zB=gB.mean(0)[:cut], nu=noise_low))
            print(f"  client {k} shard {j}: |x| {np.linalg.norm(rows[-1]['xA']):.3e} |z| "
                  f"{np.linalg.norm(rows[-1]['zB']):.3e} noise trace {noise_low:.3e}", flush=True)
    return rows


def kr_predict(X, Z, Xh, lam):
    """Kernel ridge (dual form) from centred training pairs; lam in units of mean diag of the Gram matrix."""
    xm, zm = X.mean(0), Z.mean(0)
    Xc, Zc = X - xm, Z - zm
    K = Xc @ Xc.T
    s = np.trace(K) / len(K)
    a = np.linalg.solve(K + lam * s * np.eye(len(K)), Zc)
    return zm + ((Xh - xm) @ Xc.T) @ a, zm


def loo_lambda(X, Z):
    errs = []
    for lam in LAMS:
        e = 0.0
        for i in range(len(X)):
            m = np.arange(len(X)) != i
            zh, _ = kr_predict(X[m], Z[m], X[i:i + 1], lam)
            e += float(((zh - Z[i:i + 1]) ** 2).sum())
        errs.append(e)
    return LAMS[int(np.argmin(errs))]


def evaluate(rows, scheme):
    X = np.stack([r["xA"] for r in rows])
    Z = np.stack([r["zB"] for r in rows])
    nu = np.array([r["nu"] for r in rows])
    dom = np.array([r["client"] for r in rows])
    groups = [[i] for i in range(len(rows))] if scheme == "within" else [list(np.where(dom == k)[0])
                                                                         for k in range(fl.K)]
    out = {"cv": [0.0, 0.0, 0.0], **{lam: [0.0, 0.0, 0.0] for lam in LAMS}}   # num, base, noise
    lam_cv = []
    for H in groups:
        m = np.ones(len(rows), bool)
        m[H] = False
        lam_sel = loo_lambda(X[m], Z[m])
        lam_cv.append(lam_sel)
        for lam in LAMS + ["cv"]:
            zh, zm = kr_predict(X[m], Z[m], X[H], lam_sel if lam == "cv" else lam)
            out[lam][0] += float(((zh - Z[H]) ** 2).sum())
            out[lam][1] += float(((zm - Z[H]) ** 2).sum())
            out[lam][2] += float(nu[H].sum())
    res = {}
    for lam, (num, base, noise) in out.items():
        res[str(lam)] = dict(err=num / base, err_sig=(num - noise) / (base - noise) if base > noise else float("nan"))
    res["lam_cv"] = lam_cv
    res["noise_share"] = out["cv"][2] / out["cv"][1]
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=60)
    ap.add_argument("--world", default="X")
    ap.add_argument("--theta", default=None, help="theta_*.npz from an LM1 eval run (same world and seed): measure "
                                                   "at the end of that run instead of the start point")
    args = ap.parse_args()
    torch.set_num_threads(1)
    fed, pools = fl.Fed(dev="cpu", amp=False, compile_model=False), fl.load_pools()
    train, _ = fl.make_world(pools, fl.WORLDS[args.world], args.seed)
    fed.set_sketch(train, np.random.default_rng([args.seed, 2]))      # the run's own A (LM1 sketch)
    theta, at = None, "start"
    if args.theta:
        z = np.load(args.theta)
        theta = [[torch.from_numpy(z[f"l{l}_{j}"].astype(np.float32)) for j in range(3)] for l in range(fl.L)]
        at = os.path.basename(args.theta)
    rows = shard_grads(fed, train, args.seed, theta)
    rec = dict(world=args.world, seed=args.seed, shards=SHARDS, nb_half=NB_HALF, at=at)
    lines = [f"D2 separability, world {args.world}, seed {args.seed}, at {at}; {fl.K} clients x {SHARDS} shards; "
             f"x = top layers {LOW}-{fl.L - 1} (half A), z = layers 0-{LOW - 1} (half B)"]
    for scheme in ("within", "new"):
        r = evaluate(rows, scheme)
        rec[scheme] = r
        lines.append(f"{scheme:6s}: err (CV lambda) {r['cv']['err']:.3f}, noise-corrected {r['cv']['err_sig']:.3f}; "
                     f"noise share of baseline {r['noise_share']:.3f}; lambda chosen {sorted(set(r['lam_cv']))}")
        lines.append("        per lambda: " + "  ".join(f"{lam:g}: {r[str(lam)]['err']:.3f}/{r[str(lam)]['err_sig']:.3f}"
                                                     for lam in LAMS) + "   (err/err_sig)")
    print("\n".join(lines), flush=True)
    with open(os.path.join(fl.RES, "separability.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")
    with open(os.path.join(fl.RES, "separability.txt"), "a") as f:
        f.write("\n".join(lines) + "\n\n")


if __name__ == "__main__":
    main()
