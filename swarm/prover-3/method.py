"""prover-3, claim C.3 (candidate method): stationary-optimal per-block aggregation weights in M0-lin-RE.

Family W: per-group weights w^g(omega) that are functions of the round's report METADATA omega = (who reported which
group, steps n_{g,k} run on it), with w^g_k = 0 off R_g and sum_k w^g_k = 1 on {R_g nonempty}. For w in W the
stationary excess (normalised per coordinate by D_b kappa tr-factor, H = h I) is, per group g,
    J_g(w) = t2 R ||nu - pi||^2 - t2 ||nu||^2 + E sum_k (t2 + s2/n_k) w_k^2,     nu = E w,  R = R_HB.
Unique minimiser (strictly convex quadratic on an affine set):
    w*_k(omega) = h_k (lambda(omega) + b_k),  h_k = 1/(t2 + s2/n_{g,k}),  b_k = t2 R pi_k - t2 (R-1) nu*_k,
    lambda(omega) = (1 - sum_{R_g} h_j b_j) / sum_{R_g} h_j,
with nu* the solution of the linear K x K system (I + t2 (R-1) L) nu = m + t2 R L pi,
    m_k = E[1_k h_k / H_R],  L_kj = E[1_k 1_j (h_k delta_kj - h_k h_j / H_R)],  H_R = sum_{R_g} h_j.
"""
import sys, os
import itertools
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m0_exact import step_sequences


def omega_law(inst, arm, **kw):
    """Joint law of report metadata: list of (prob, N) with N[k, g] = steps client k ran on group g (0 = no report)."""
    per = []
    for k in range(inst.K):
        o = []
        tot = 0.0
        for pr, ph in step_sequences(inst, k, arm, **kw):
            ng = np.zeros(inst.G, int)
            for gs, n in ph:
                for g in gs:
                    ng[g] += n
            o.append((pr, ng)); tot += pr
        if tot < 1 - 1e-15:
            o.append((1 - tot, np.zeros(inst.G, int)))
        # merge identical
        mg = {}
        for pr, ng in o:
            mg[tuple(ng)] = mg.get(tuple(ng), 0.0) + pr
        per.append([(pr, np.array(n)) for n, pr in mg.items() if pr > 0])
    out = []
    for combo in itertools.product(*per):
        pr = float(np.prod([c[0] for c in combo]))
        out.append((pr, np.array([c[1] for c in combo])))
    return out


def J_of(W, P, N, g, t2, s2, R, pi):
    """normalised stationary objective of a weight table W[omega, k] for group g."""
    nu = P @ W
    c = np.where(N[:, :, g] > 0, t2 + s2 / np.maximum(N[:, :, g], 1), 0.0)
    return t2 * R * ((nu - pi) ** 2).sum() - t2 * (nu ** 2).sum() + P @ (c * W ** 2).sum(1), nu


def uniform_weights(N, g, pi):
    rep = N[:, :, g] > 0
    W = rep * pi[None, :]
    return W / np.maximum(W.sum(1, keepdims=True), 1e-300)


def optimal_weights(N, P, g, t2, s2, R, pi):
    rep = N[:, :, g] > 0
    K = N.shape[1]
    h = np.where(rep, 1.0 / (t2 + s2 / np.maximum(N[:, :, g], 1)), 0.0)
    HR = h.sum(1)
    ok = HR > 0
    hn = np.where(ok[:, None], h / np.where(ok, HR, 1)[:, None], 0.0)
    m = P @ hn
    L = np.einsum("w,wk,kj->kj", P, h, np.eye(K)) - np.einsum("w,wk,wj->kj", P, h, hn)
    a, b = t2 * R, t2
    nu = np.linalg.solve(np.eye(K) + (a - b) * L, m + a * L @ pi)
    beta = a * pi - (a - b) * nu
    lam = np.where(ok, (1 - (h * beta).sum(1)) / np.where(ok, HR, 1), 0.0)
    W = h * (lam[:, None] + beta[None, :])
    return W, nu


def evaluate(inst, arm, t2, s2, R, **kw):
    """returns dict(J_uniform, J_opt) summed over groups, and per-group weights."""
    law = omega_law(inst, arm, **kw)
    P = np.array([x[0] for x in law]); N = np.array([x[1] for x in law])
    out = dict(J_uniform=0.0, J_opt=0.0, W={}, P=P, N=N)
    for g in range(inst.G):
        Wu = uniform_weights(N, g, inst.pi)
        Wo, nuo = optimal_weights(N, P, g, t2[g], s2[g], R, inst.pi)
        Ju, _ = J_of(Wu, P, N, g, t2[g], s2[g], R, inst.pi)
        Jo, nu_chk = J_of(Wo, P, N, g, t2[g], s2[g], R, inst.pi)
        assert np.allclose(nu_chk, nuo, atol=1e-9), "fixed point of nu not consistent"
        out["J_uniform"] += Ju; out["J_opt"] += Jo; out["W"][g] = Wo
    return out


def weight_lookup(inst, arm, t2, s2, R, **kw):
    """wfun(g, NGg) for m0_mc.simulate: optimal weights looked up by the steps-run vector of group g."""
    law = omega_law(inst, arm, **kw)
    P = np.array([x[0] for x in law]); N = np.array([x[1] for x in law])
    tables = []
    for g in range(inst.G):
        Wo, _ = optimal_weights(N, P, g, t2[g], s2[g], R, inst.pi)
        tables.append({tuple(N[i, :, g]): Wo[i] for i in range(len(P))})

    def wfun(g, NGg):
        tab = tables[g]
        return np.array([tab[tuple(r)] for r in NGg])
    return wfun
