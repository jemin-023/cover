"""k6_crossblock: can a weak client's lower-layer core-gradient deviation be predicted from its
top-layer deviation, using the other clients as (x_j, z_j) training pairs? (cross-block borrowing)

x_k = deviation of client k's core gradient in the top layer (layer 2, the only layer weak clients
train); z_k = concat of its deviations in layers 0 and 1. A deviation is taken against the uniform
(pi-weighted) mean gradient at the same core point, so x and z measure disagreement between clients,
not gradient magnitude.

Note on the h=0..4 rows: with uniform PI the deviations satisfy sum_k d[k] = 0 exactly, hence
x_h = -sum_{j!=h} x_j and z_h = -sum_{j!=h} z_j. A linear map fitted on the other four clients is
therefore exact on the fifth by linearity alone; the ridge h=0..4 numbers measure arithmetic, not
transfer. The supplementary table replaces the held-out target by a fresh draw from client 4's
domain (its test set), whose deviation is not tied by that identity, which is the honest test.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import smallnet as sm  # noqa: E402

SEEDS = range(5)
CKPTS = (0, 50, 200)
LR = 0.1
TOP = sm.L - 1
LOW = list(range(TOP))
LAMBDAS = (1e-3, 1e-2, 1e-1, 1.0, 10.0)
WEAK = 4
STRONG = [k for k in range(sm.K) if k != WEAK]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results",
                   "k6_crossblock.txt")


def mixture_grads(core, S, train):
    """Full-batch core gradients G[k][l] for every client and layer (lowest=0 for everyone)."""
    Ws = core.weights(S)
    G = []
    for k in range(sm.K):
        X, y = train[k]
        _, g = sm.loss_grads(Ws, X, y, lowest=0)
        G.append([core.grad(g[l], l) for l in range(sm.L)])
    return G, Ws


def deviations(G):
    """d[k][l] = G[k][l] - sum_j PI[j] G[j][l], flattened; also returns the mean gradient."""
    mean = [sum(sm.PI[k] * G[k][l] for k in range(sm.K)) for l in range(sm.L)]
    return [[(G[k][l] - mean[l]).ravel() for l in range(sm.L)] for k in range(sm.K)], mean


def snapshots(seed):
    """Deviations at 0/50/200 steps of full-batch GD on the uniform mixture (all layers, all clients),
    plus the same for a fresh draw from client 4's domain (its test set)."""
    W0, train, test, _ = sm.make_world(seed)
    rng = np.random.default_rng(seed + 11)
    U, V = sm.core_bases(W0, train, rng)
    core = sm.Core(W0, U, V)
    S = [np.zeros((U[l].shape[1], V[l].shape[1])) for l in range(sm.L)]
    snaps, fresh, resid = {}, {}, 0.0
    for step in range(CKPTS[-1] + 1):
        G, Ws = mixture_grads(core, S, train)
        if step in CKPTS:
            d, mean = deviations(G)
            snaps[step] = d
            Xf, yf = test[WEAK]
            _, gf = sm.loss_grads(Ws, Xf, yf, lowest=0)
            fresh[step] = [(core.grad(gf[l], l) - mean[l]).ravel() for l in range(sm.L)]
            for l in range(sm.L):
                resid = max(resid, float(np.linalg.norm(d[WEAK][l] + sum(d[k][l] for k in STRONG))
                                         / max(np.linalg.norm(d[WEAK][l]), 1e-300)))
        if step == CKPTS[-1]:
            break
        for l in range(sm.L):
            S[l] = S[l] - LR * sum(sm.PI[k] * G[k][l] for k in range(sm.K))
    return snaps, fresh, resid


def rel_err(pred, target):
    return float(np.sum((pred - target) ** 2) / max(float(np.sum(target ** 2)), 1e-300))


def ridge_fit(X, Z, lam):
    """B (dim z x dim x) minimising ||B X - Z||^2 + lam * mean_j ||x_j||^2 * ||B||_F^2."""
    scale = lam * float(np.mean(np.sum(X * X, axis=0)))
    A = X @ X.T + scale * np.eye(X.shape[0])
    return np.linalg.solve(A, X @ Z.T).T


def pairs(d, ks):
    X = np.stack([d[k][TOP] for k in ks], axis=1)
    Z = np.stack([np.concatenate([d[k][l] for l in LOW]) for k in ks], axis=1)
    return X, Z


def loo_lambda(X, Z):
    """Lambda minimising leave-one-out relative error on the training pairs; refit on all of them."""
    loo = {}
    for lam in LAMBDAS:
        e = []
        for i in range(X.shape[1]):
            keep = [j for j in range(X.shape[1]) if j != i]
            B = ridge_fit(X[:, keep], Z[:, keep], lam)
            e.append(rel_err(B @ X[:, i], Z[:, i]))
        loo[lam] = float(np.mean(e))
    lam = min(LAMBDAS, key=lambda v: loo[v])
    return lam, ridge_fit(X, Z, lam)


def evaluate(d, h):
    """method -> (relative error, selected lambda, {lambda: error}) for held-out client h."""
    tr = [k for k in range(sm.K) if k != h]
    X, Z = pairs(d, tr)
    xh = d[h][TOP]
    zh = np.concatenate([d[h][l] for l in LOW])
    out = {"pool": (1.0, np.nan, None)}              # predict 0: exactly 1 by construction

    errs = {}
    for lam in LAMBDAS:
        B = ridge_fit(X, Z, lam)
        errs[lam] = rel_err(B @ xh, zh)
    lam_best = min(LAMBDAS, key=lambda v: errs[v])
    out["ridge-best"] = (errs[lam_best], lam_best, errs)

    lam_loo, B = loo_lambda(X, Z)
    out["ridge-LOO"] = (rel_err(B @ xh, zh), lam_loo, None)

    cos = [(float(xh @ x) / max(np.linalg.norm(xh) * np.linalg.norm(x), 1e-300), j)
           for j, x in zip(tr, X.T)]
    j = max(cos)[1]
    pred = Z[:, tr.index(j)] * float(xh @ d[j][TOP]) / max(float(d[j][TOP] @ d[j][TOP]), 1e-300)
    out["nn-scaled"] = (rel_err(pred, zh), np.nan, None)
    return out


def evaluate_fresh(d, df):
    """Same four training pairs as h=4, target = fresh draw from client 4's domain (no identity)."""
    X, Z = pairs(d, STRONG)
    xf, zf = df[TOP], np.concatenate([df[l] for l in LOW])
    errs = {}
    for lam in LAMBDAS:
        B = ridge_fit(X, Z, lam)
        errs[lam] = rel_err(B @ xf, zf)
    lam_best = min(LAMBDAS, key=lambda v: errs[v])
    lam_loo, B = loo_lambda(X, Z)
    return {"ridge-new": (rel_err(B @ xf, zf), lam_loo, errs),
            "ridge-new-best": (errs[lam_best], lam_best, errs)}


METHODS = ("pool", "ridge-best", "ridge-LOO", "nn-scaled")


def main():
    acc = {(c, m): {"weak": [], "all": [], "lam_best": [], "lam_loo": []}
           for c in CKPTS for m in METHODS}
    by_lam = {(c, m): {lam: [] for lam in LAMBDAS}
              for c in CKPTS for m in ("ridge-best", "ridge-new", "ridge-new-best")}
    resid = 0.0
    for seed in SEEDS:
        snaps, fresh, r = snapshots(seed)
        resid = max(resid, r)
        for c in CKPTS:
            for h in range(sm.K):
                res = evaluate(snaps[c], h)
                for m in METHODS:
                    e, lam, errs = res[m]
                    a = acc[(c, m)]
                    a["all"].append(e)
                    if h == WEAK:
                        a["weak"].append(e)
                    if lam == lam and m.startswith("ridge"):
                        a["lam_best" if m == "ridge-best" else "lam_loo"].append(lam)
                    if errs is not None:
                        for lam_v, ev in errs.items():
                            by_lam[(c, m)][lam_v].append(ev)
            for m, (e, lam, errs) in evaluate_fresh(snaps[c], fresh[c]).items():
                a = acc.setdefault((c, m), {"weak": [], "all": [], "lam_best": [], "lam_loo": []})
                a["weak"].append(e)
                a["all"].append(e)
                a["lam_loo" if m == "ridge-new" else "lam_best"].append(lam)
                for lam_v, ev in errs.items():
                    by_lam[(c, m)][lam_v].append(ev)

    lines = [
        "k6_crossblock: borrow a client's lower-layer gradient deviation from its top-layer one",
        f"seeds 0-4 | full-batch GD checkpoints 0/50/200 (lr {LR}, uniform mixture, core rank {sm.RANK})",
        f"x = top-layer deviation (layer {TOP}, {sm.RANK ** 2} dims), z = layers {LOW} "
        f"({2 * sm.RANK ** 2} dims); 4 training clients per held-out h",
        "relative error ||pred - z_h||^2 / ||z_h||^2   (1.0 = no better than predicting 0)",
        "",
        "main table (exactly the h=0..4 protocol; see identity note below)",
        f"{'ckpt':>4s} {'method':13s} {'err h=4':>8s} {'err all h':>9s} {'lam best':>9s} {'lam LOO':>9s}",
    ]
    for c in CKPTS:
        for m in METHODS:
            a = acc[(c, m)]
            w = float(np.mean(a["weak"]))
            al = float(np.mean(a["all"]))
            lb = np.exp(np.mean(np.log(a["lam_best"]))) if a["lam_best"] else np.nan
            ll = np.exp(np.mean(np.log(a["lam_loo"]))) if a["lam_loo"] else np.nan
            lines.append(f"{c:4d} {m:13s} {w:8.4f} {al:9.4f} "
                         f"{'-' if np.isnan(lb) else f'{lb:9.2e}'} {'-' if np.isnan(ll) else f'{ll:9.2e}'}")
        lines.append("")
    lines.append("lambda columns: geometric mean over the selected lambda (5 seeds x 5 h; lambda units are")
    lines.append("mean_j ||x_j||^2 of the 4 training clients)")
    lines.append("")
    lines.append("per-checkpoint best lambda for ridge-best (min mean test error over 5 seeds x 5 h)")
    for c in CKPTS:
        means = {lam: float(np.mean(by_lam[(c, "ridge-best")][lam])) for lam in LAMBDAS}
        lam = min(LAMBDAS, key=lambda v: means[v])
        lines.append(f"  ckpt {c:3d}: lam {lam:g} -> err {means[lam]:.4f}   ("
                     + "  ".join(f"{v:g}:{means[v]:.4f}" for v in LAMBDAS) + ")")
    lines.append("")
    lines.append("lambda selected by inner LOO on the 4 training clients (counts over 5 seeds x 5 h)")
    for c in CKPTS:
        v = np.array(acc[(c, "ridge-LOO")]["lam_loo"])
        lines.append(f"  ckpt {c:3d}: " + "  ".join(f"{lam:g}:{int((v == lam).sum())}" for lam in LAMBDAS))
    lines.append("")
    lines.append("answer: pool predicts 0 and scores exactly 1 by construction; scaled 1-NN stays near 1")
    lines.append("(0.92-0.94): borrowing from the single most similar client fails. ridge h=0..4 is exact by")
    lines.append(f"the identity sum_k d[k] = 0 (max residual {resid:.1e}), so its ~0 rows are arithmetic, not")
    lines.append("transfer. ridge-LOO (fit on 3 of the 4 training clients) is the only non-vacuous")
    lines.append("h=0..4 number; the supplementary table removes the identity from the target entirely.")
    lines.append("")
    lines.append("supplementary: identical 4 training pairs as h=4 (clients 0-3), but the target is a fresh")
    lines.append("full-batch gradient on client 4's test set, so the identity does not apply")
    lines.append(f"{'ckpt':>4s} {'method':14s} {'err':>8s} {'lam':>9s}")
    for c in CKPTS:
        for m in ("ridge-new", "ridge-new-best"):
            a = acc[(c, m)]
            lam = (np.exp(np.mean(np.log(a["lam_loo"]))) if m == "ridge-new"
                   else np.exp(np.mean(np.log(a["lam_best"]))))
            lines.append(f"{c:4d} {m:14s} {float(np.mean(a['all'])):8.4f} {lam:9.2e}")
        means = {lam: float(np.mean(by_lam[(c, "ridge-new")][lam])) for lam in LAMBDAS}
        lines.append("     per-lambda: " + "  ".join(f"{v:g}:{means[v]:.4f}" for v in LAMBDAS))
    text = "\n".join(lines)
    print(text)
    with open(OUT, "w") as f:
        f.write(text + "\n")


if __name__ == "__main__":
    main()
