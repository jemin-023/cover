"""Falsifier's independent implementation of prover-3's PW-COVER weights (C3_statement.md) as an m0_sim aggregator.
Only the weight FORMULA is taken from the statement; the participation law, nu*, J and the aggregator are written
from scratch here (step law: m0_sim.step_dist).

Groups: g = "T" (top blocks, >= L - top_k, reached by every reporter) and g = "B" (lower blocks).
Report metadata for group g: n_k = steps client k ran on g (0 = no report of g)."""
import itertools
import numpy as np
from m0_sim import step_dist


def R_HB(alpha_h, beta):
    return (1 - beta) * (2 * (1 + beta) - alpha_h) / (alpha_h * (1 + beta))


def client_laws(w, alloc, group, rho):
    """per client: list of (n, prob) for steps run on `group` under allocation 'COVER' | 'top' (top-only FedNova)."""
    laws = []
    for k in range(w.K):
        weak = w.lowest[k] > 0
        if weak and alloc == "COVER":
            dist = step_dist(w, k, rho)
        elif weak and alloc == "top" and group == "B":
            dist = np.zeros(w.s[k] + 1)
            dist[0] = 1.0
        else:
            dist = step_dist(w, k, "full")
        laws.append([(n, p) for n, p in enumerate(dist) if p > 0])
    return laws


def omega_table(w, alloc, group, rho):
    """joint law: P (n_omega,), N (n_omega, K)."""
    laws = client_laws(w, alloc, group, rho)
    Ps, Ns = [], []
    for combo in itertools.product(*laws):
        Ps.append(np.prod([c[1] for c in combo]))
        Ns.append([c[0] for c in combo])
    return np.array(Ps), np.array(Ns)


def h_of(N, t2, s2):
    return np.where(N > 0, 1.0 / (t2 + s2 / np.maximum(N, 1)), 0.0)


def nu_star(P, N, t2, s2, R, pi):
    """solve (I + t2 (R-1) L) nu = m + t2 R L pi  (C3 (i)); returns nu*."""
    K = N.shape[1]
    h = h_of(N, t2, s2)
    HR = h.sum(1)
    ok = HR > 0
    inv = np.where(ok, 1 / np.where(ok, HR, 1), 0)
    m = P @ (h * inv[:, None])
    L = np.diag(P @ h) - np.einsum("w,wk,wj->kj", P * inv, h, h)
    return np.linalg.solve(np.eye(K) + t2 * (R - 1) * L, m + t2 * R * L @ pi)


def pw_weights(N, nu, t2, s2, R, pi):
    """w*_k = h_k (lam + b_k), b = t2 R pi - t2 (R-1) nu, lam = (1 - sum h b)/sum h ; rows of N = rounds."""
    h = h_of(N, t2, s2)
    b = t2 * R * pi - t2 * (R - 1) * nu
    HR = h.sum(-1)
    ok = HR > 0
    lam = np.where(ok, (1 - (h * b).sum(-1)) / np.where(ok, HR, 1), 0)
    return np.where(N > 0, h * (lam[..., None] + b), 0.0)


def uniform_w(N, pi):
    W = (N > 0) * pi
    s = W.sum(-1, keepdims=True)
    return np.where(s > 0, W / np.where(s > 0, s, 1), 0)


def stepprop_w(N):
    s = N.sum(-1, keepdims=True)
    return np.where(s > 0, N / np.where(s > 0, s, 1), 0.0)


def J(P, N, W, t2, s2, R, pi):
    """J_g(w) = t2 R ||nu - pi||^2 - t2 ||nu||^2 + E sum_k (t2 + s2/n_k) w_k^2  (C3 (i))."""
    nu = P @ W
    c = np.where(N > 0, t2 + s2 / np.maximum(N, 1), 0.0)
    return t2 * R * ((nu - pi) ** 2).sum() - t2 * (nu ** 2).sum() + P @ (c * W ** 2).sum(1)


# ---------------------------------------------------------------- m0_sim aggregator
def make_agg(w, alloc, rho, t2, s2, R, rule="pw", top_k=2):
    """rule: 'pw' (w*), 'uniform', 'debias' (w* with s2 -> 0), 'stepprop' (w* with t2 -> 0 == n_k/sum n).
    t2, s2: dicts {'T': , 'B': } of the (possibly mis-specified) inputs used by the server."""
    nus = {}
    for g in ("T", "B"):
        P, N = omega_table(w, alloc, g, rho)
        s2g = s2[g] * (1e-12 if rule == "debias" else 1.0)
        nus[g] = nu_star(P, N, t2[g], s2g, R, w.pi)
    lowT = w.L - top_k

    def agg(y, Rm, counts, ctx):
        S, K, L, d = y.shape
        wt = np.zeros((S, K, L))
        for g, blocks in (("T", range(lowT, w.L)), ("B", range(0, lowT))):
            if len(blocks) == 0:
                continue
            l0 = blocks[0]
            N = np.where(Rm[:, :, l0], counts[:, :, l0], 0)
            if rule == "pw":
                W = pw_weights(N, nus[g], t2[g], s2[g], R, w.pi)
            elif rule == "debias":
                W = pw_weights(N, nus[g], t2[g], s2[g] * 1e-12, R, w.pi)
            elif rule == "stepprop":
                W = stepprop_w(N)
            else:
                W = uniform_w(N, w.pi)
            for l in blocks:
                wt[:, :, l] = W
        has = Rm.any(1)
        g = w.tau_eff * np.einsum("skl,skld->sld", wt, y)
        return g, has
    agg.nus = nus
    return agg
