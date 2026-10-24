"""K10: offset-corrected aggregation (two-way fixed effects y_{k,t} = mu_t + b_k + eps), from the K8 toy finding.

Per block: present clients' measurements are corrected by their persistent offset estimate b_k, the common direction
mu_t is pooled from the corrected measurements (pi-weighted, or inverse-variance: precision decides whom we listen to
for mu, never whose objective counts), and the target is mu + sum_k pi_k b_k over every client ever seen, so absent
and departed clients stay in the objective with their offset riding on the current common direction.
Offsets are smoothed by an EMA (alpha): they drift only with the cross-client Hessian difference.
VARP (FedVARP/SAGA with pi weights) is the alpha = 1, pi-pooled, frozen-raw-memory relative for comparison.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import harness as h
import smallnet as sm


def ridge_map(Xs, Zs, lam=0.02):
    """Dual-form ridge from top offsets Xs to block offsets Zs (lists of vectors, one per fitting client):
    returns predict(x) = Z (X^T X + lam tr(X^T X)/n I)^{-1} X^T x."""
    X, Z = np.stack(Xs, 1), np.stack(Zs, 1)
    G = X.T @ X
    M = Z @ np.linalg.inv(G + lam * np.trace(G) / len(Xs) * np.eye(len(Xs)))
    return lambda x: M @ (X.T @ x)


def loo_r2(Xs, Zs, lam=0.02):
    """Cross-fitted (leave-one-client-out) R^2 of the borrowing map against predicting a zero offset (= the pool);
    needs >= 3 fitting clients. R^2 > 0 means borrowing beats no borrowing out of sample."""
    n = len(Xs)
    if n < 3:
        return -np.inf
    sse = sst = 0.0
    for i in range(n):
        rest = [j for j in range(n) if j != i]
        pred = ridge_map([Xs[j] for j in rest], [Zs[j] for j in rest], lam)(Xs[i])
        sse += float(np.sum((Zs[i] - pred) ** 2))
        sst += float(np.sum(Zs[i] ** 2))
    return 1.0 - sse / max(sst, 1e-300)


def ofs_plugin(alpha=0.2, precision=True, ck=False, guard=False):
    """ck: cross-block borrowing. A client that never trains block l (weak, top-only) gets a predicted offset
    A_l b_top, with A_l a ridge map (dual form) fitted on the clients whose offsets exist in both blocks.
    guard: borrow only while the map's cross-fitted (leave-one-client-out) R^2 is > 0."""
    b, sig = {}, {}
    top = sm.L - 1

    def f(t, reps, raw, present, lr, tau_eff, S):
        mus = {}
        for l in range(sm.L):
            P = [k for k in reps if l in reps[k]]
            if not P:
                continue
            for k in P:
                sig[(k, l)] = reps[k][l][1]
            w = np.array([1 / max(sig[(k, l)], 1e-12) if precision else sm.PI[k] for k in P])
            mus[l] = sum(wi * (reps[k][l][0] - b.get((k, l), 0.0)) for wi, k in zip(w, P)) / w.sum()
            for k in P:
                r = reps[k][l][0] - mus[l]
                b[(k, l)] = r if (k, l) not in b else b[(k, l)] + alpha * (r - b[(k, l)])
        out = []
        for l in range(sm.L):
            if l not in mus:
                out.append(None)
                continue
            terms = {k: b[(k, l)] for k in range(sm.K) if (k, l) in b}
            if ck and l != top:
                J = [k for k in terms if (k, top) in b]
                weak = [k for k in range(sm.K) if (k, top) in b and (k, l) not in b]
                if weak and len(J) >= 2 and (not guard or loo_r2([b[(j, top)] for j in J], [b[(j, l)] for j in J]) > 0):
                    X = np.stack([b[(j, top)] for j in J], 1)
                    Z = np.stack([b[(j, l)] for j in J], 1)
                    G = X.T @ X
                    M = Z @ np.linalg.inv(G + 0.02 * np.trace(G) / len(J) * np.eye(len(J)))
                    for k in weak:
                        terms[k] = M @ (X.T @ b[(k, top)])
            Pi = sum(sm.PI[k] for k in terms)
            out.append(-lr * tau_eff * (mus[l] + sum(sm.PI[k] / Pi * v for k, v in terms.items())))
        return out
    return f


def varp_plugin():
    mem = {}

    def f(t, reps, raw, present, lr, tau_eff, S):
        out = []
        for l in range(sm.L):
            P = [k for k in reps if l in reps[k]]
            seen = sorted({k for (k, ll) in mem if ll == l} | set(P))
            if not P:
                out.append(None)
                continue
            Pi_s, Pi_p = sum(sm.PI[k] for k in seen), sum(sm.PI[k] for k in P)
            g = sum(sm.PI[k] / Pi_s * mem.get((k, l), 0.0) for k in seen) + \
                sum(sm.PI[k] / Pi_p * (reps[k][l][0] - mem.get((k, l), 0.0)) for k in P)
            for k in P:
                mem[(k, l)] = reps[k][l][0]
            out.append(-lr * tau_eff * g)
        return out
    return f


G = h.MOM_GRID + h.ADAM_GRID
h.ARMS.update({
    "OFS a.2 prec": (G, lambda: dict(method="plugin", pi="unif", plugin=ofs_plugin(0.2, True))),
    "OFS a.05 prec": (G, lambda: dict(method="plugin", pi="unif", plugin=ofs_plugin(0.05, True))),
    "OFS a.2 pi":   (G, lambda: dict(method="plugin", pi="unif", plugin=ofs_plugin(0.2, False))),
    "OFS+CK a.2":   (G, lambda: dict(method="plugin", pi="unif", plugin=ofs_plugin(0.2, True, True))),
    "VARP":         (G, lambda: dict(method="plugin", pi="unif", plugin=varp_plugin())),
})

if __name__ == "__main__":
    worlds = sys.argv[1].split(",") if len(sys.argv) > 1 else ["S2", "O", "L"]
    h.main(["OFS a.2 prec", "OFS a.05 prec", "OFS a.2 pi", "OFS+CK a.2", "VARP"], worlds, ref="FedNova",
           out=f"results/k10_{'_'.join(worlds)}.json", tag="K10 offset")
