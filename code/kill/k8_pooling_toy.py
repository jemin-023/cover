"""K8 kill test: temporal pooling vs cross-sectional shrinkage for a federated target gradient.

Linear-Gaussian toy, D=50 coordinates, K=5 clients, T=2000 rounds, uniform target weights pi=1/K.
    b_k ~ N(0, tau2 I) fixed,  mu_0 = 0,  mu_{t+1} = mu_t + N(0, s2 I)
    g_{k,t} = mu_t + b_k,       target  g_t = mu_t + sum_k pi_k b_k
    client k present with prob q_k; if present  y_{k,t} = g_{k,t} + N(0, v_k I)

Causal estimators (round t sees only data up to t):
    E1 FedNova           pi-weighted mean over the present clients
    E2 FedNova + EMA     EMA(beta) of E1, oracle-tuned beta on the reported grid
    E3 IPW + EMA         1/q_k reweighted sum, then the same EMA
    E4 KalmanMem-pi      per-client per-coordinate scalar Kalman memory, pi-averaged
    E5 CHORUS            same memories, DerSimonian-Laird empirical-Bayes pooling
    E6 Oracle            exact joint Kalman filter on (mu, b_1..b_K): the posterior mean

Metric: mean_{t>=200} ||g_hat_t - g_t||^2 / D, then mean over 5 seeds.
Output: MSE and ratio to oracle for s2 in {1e-4, 1e-3, 1e-2, 1e-1, 1}.
"""
import os

import numpy as np

D, K, T = 50, 5, 2000
TAU2 = 1.0
PI = np.full(K, 1.0 / K)
Q = np.array([1.0, 0.9, 0.8, 0.6, 0.5])
V = np.array([0.1, 0.3, 1.0, 3.0, 10.0])
S2_GRID = [1e-4, 1e-3, 1e-2, 1e-1, 1.0]
BETAS = [0.0, 0.5, 0.8, 0.9, 0.95, 0.98, 0.99]
SEEDS = 5
WARM = 200


# ---------------------------------------------------------------- simulation
def simulate(s2, seed):
    """Returns (y, present, target). y is (T,K,D) and meaningless where absent; target is (T,D)."""
    rng = np.random.default_rng(seed)
    b = rng.normal(0.0, np.sqrt(TAU2), size=(K, D))           # fixed per seed
    inc = rng.normal(0.0, np.sqrt(s2), size=(T, D))
    inc[0] = 0.0                                              # mu_0 = 0
    mu = np.cumsum(inc, axis=0)                               # (T,D)
    g = mu[:, None, :] + b[None, :, :]                        # (T,K,D)
    present = rng.random((T, K)) < Q[None, :]
    y = g + rng.normal(0.0, 1.0, size=(T, K, D)) * np.sqrt(V)[None, :, None]
    target = mu + PI @ b
    return y, present, target


# ---------------------------------------------------------------- estimators
def fednova(y, present):
    """E1: pi-weighted mean over present clients, hold previous value if nobody reports."""
    w = PI[None, :] * present
    num = np.einsum("tk,tkd->td", w, np.where(present[:, :, None], y, 0.0))
    den = w.sum(1)
    est = np.empty((T, D))
    last = np.zeros(D)
    for t in range(T):
        if den[t] > 0.0:
            last = num[t] / den[t]
        est[t] = last
    return est


def ipw_raw(y, present):
    """E3 pre-EMA: sum over present clients of pi_k y_k / q_k."""
    w = PI[None, :] / Q[None, :] * present
    num = np.einsum("tk,tkd->td", w, np.where(present[:, :, None], y, 0.0))
    est = np.empty((T, D))
    last = np.zeros(D)
    hit = present.any(1)
    for t in range(T):
        if hit[t]:
            last = num[t]
        est[t] = last
    return est


def ema(x, beta):
    out = np.empty_like(x)
    acc = x[0].copy()
    out[0] = acc
    for t in range(1, T):
        acc = beta * acc + (1.0 - beta) * x[t]
        out[t] = acc
    return out


def chorus_pool(m, P, pi):
    """DL empirical-Bayes pooling of memories m (n,D) with error variances P (n,), target weights pi (n,)."""
    n = len(P)
    if n < 2:
        return m[0].copy()
    u = 1.0 / P
    su = u.sum()
    mbar = (u[:, None] * m).sum(0) / su
    dev = m - mbar
    Qstat = float((u * (dev * dev).sum(1) / D).sum())
    spread = su - (u * u).sum() / su
    tau2 = max(0.0, (Qstat - (n - 1)) / spread) if spread > 1e-300 else 0.0
    w = 1.0 / (P + tau2)
    lam = tau2 / (tau2 + P)
    Lam = float((pi * (1.0 - lam)).sum())
    omega = pi * lam + Lam * w / w.sum()
    return omega @ m


def memories(y, present, s2):
    """E4/E5: per-client per-coordinate scalar Kalman memory of g_{k,t} = mu_t + b_k."""
    m = np.zeros((K, D))
    P = np.zeros(K)
    seen = np.zeros(K, bool)
    est4 = np.zeros((T, D))
    est5 = np.zeros((T, D))
    for t in range(T):
        P[seen] += s2                                         # random-walk prediction
        for k in np.nonzero(present[t])[0]:
            yk = y[t, k]
            if not seen[k]:
                m[k] = yk
                P[k] = V[k]
                seen[k] = True
            else:
                Kg = P[k] / (P[k] + V[k])
                m[k] += Kg * (yk - m[k])
                P[k] = (1.0 - Kg) * P[k]
        idx = np.nonzero(seen)[0]
        pi_s = PI[idx] / PI[idx].sum()
        est4[t] = pi_s @ m[idx]
        est5[t] = chorus_pool(m[idx], P[idx], pi_s)
    return est4, est5


def oracle(y, present, s2):
    """E6: exact Kalman filter on x=(mu, b_1..b_K) per coordinate; estimate c'x with c=(1, pi)."""
    n = K + 1
    c = np.concatenate(([1.0], PI))
    Qm = np.zeros((n, n))
    Qm[0, 0] = s2
    I = np.eye(n)
    x = np.zeros((n, D))
    P = np.diag(np.concatenate(([1e-8], np.full(K, TAU2))))
    out = np.zeros((T, D))
    for t in range(T):
        if t > 0:
            P = P + Qm                                        # F = I
        idx = np.nonzero(present[t])[0]
        if idx.size:
            H = np.zeros((idx.size, n))
            H[:, 0] = 1.0
            H[np.arange(idx.size), 1 + idx] = 1.0
            R = np.diag(V[idx])
            S = H @ P @ H.T + R
            Kg = np.linalg.solve(S, (P @ H.T).T).T           # (n, n_obs)
            x = x + Kg @ (y[t, idx] - H @ x)
            IKH = I - Kg @ H                                 # Joseph form
            P = IKH @ P @ IKH.T + Kg @ R @ Kg.T
        out[t] = c @ x
    return out


# ---------------------------------------------------------------- driver
def mse(est, target):
    err = ((est[WARM:] - target[WARM:]) ** 2).mean(1)         # mean over coordinates
    return float(err.mean())


def main():
    names = ["E1 FedNova", "E2 FedNova+EMA", "E3 IPW+EMA", "E4 KalmanMem-pi",
             "E5 CHORUS", "E6 Oracle"]
    res = {nm: {s2: [] for s2 in S2_GRID} for nm in names}
    beta_res = {nm: {s2: {b: [] for b in BETAS} for s2 in S2_GRID} for nm in ("E2 FedNova+EMA", "E3 IPW+EMA")}

    for s2 in S2_GRID:
        for seed in range(SEEDS):
            y, present, target = simulate(s2, seed)
            e1 = fednova(y, present)
            e3r = ipw_raw(y, present)
            e4, e5 = memories(y, present, s2)
            e6 = oracle(y, present, s2)
            res["E1 FedNova"][s2].append(mse(e1, target))
            res["E4 KalmanMem-pi"][s2].append(mse(e4, target))
            res["E5 CHORUS"][s2].append(mse(e5, target))
            res["E6 Oracle"][s2].append(mse(e6, target))
            for beta in BETAS:
                beta_res["E2 FedNova+EMA"][s2][beta].append(mse(ema(e1, beta), target))
                beta_res["E3 IPW+EMA"][s2][beta].append(mse(ema(e3r, beta), target))

    best_beta = {}
    for nm in beta_res:
        best_beta[nm] = {}
        for s2 in S2_GRID:
            avg = {b: float(np.mean(beta_res[nm][s2][b])) for b in BETAS}
            b = min(avg, key=avg.get)
            best_beta[nm][s2] = (b, avg[b])
            res[nm][s2] = beta_res[nm][s2][b]

    avg = {nm: {s2: float(np.mean(res[nm][s2])) for s2 in S2_GRID} for nm in names}
    orc = avg["E6 Oracle"]

    for s2 in S2_GRID:
        for nm in names:
            if avg[nm][s2] < orc[s2] * (1.0 - 1e-12):
                raise RuntimeError(f"{nm} beats the oracle at s2={s2:g} ({avg[nm][s2]:.6g} < {orc[s2]:.6g})")

    head = "estimator".ljust(18) + "".join(f"s2={s2:g}".ljust(19) for s2 in S2_GRID)
    lines = [head]
    for nm in names:
        cells = "".join(f"{avg[nm][s2]:.6f} ({avg[nm][s2] / orc[s2]:6.2f}x)".ljust(19)
                        for s2 in S2_GRID)
        lines.append(nm.ljust(18) + cells)
    lines.append("")
    lines.append("oracle MSE (abs)".ljust(18) + "".join(f"{orc[s2]:.6f}".ljust(19) for s2 in S2_GRID))
    lines.append("best beta E2".ljust(18) + "".join(f"{best_beta['E2 FedNova+EMA'][s2][0]:g}".ljust(19)
                                                  for s2 in S2_GRID))
    lines.append("best beta E3".ljust(18) + "".join(f"{best_beta['E3 IPW+EMA'][s2][0]:g}".ljust(19)
                                                  for s2 in S2_GRID))
    lines.append("")
    lines.append("MSE = mean_{t>=200} ||g_hat-g||^2/D, then mean over 5 seeds; ratio to E6 (exact posterior mean).")
    text = "\n".join(lines) + "\n"
    print(text, end="")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "k8_pooling_toy.txt")
    with open(out, "w") as f:
        f.write(text)


if __name__ == "__main__":
    main()
