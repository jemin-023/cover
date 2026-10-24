#!/usr/bin/env python3
"""check_07_coverage.py -- Monte Carlo checks of three closed forms.

[1]  Coverage floor for an exchangeable Gaussian target with a flat prior on mu:
         MSE = tau2 * (sum_{k in Out} pi_k^2 + Pi_out^2 / n)
[1b] Renormalised-coverage estimator is never better than the floor:
         MSE = tau2 * (sum_Out pi_k^2 + Pi_out^2 * sum_N (pi_k/Pi_N)^2) >= floor
[1c] iid measurement noise on the observed g_k cannot push the Bayes MSE
     below the floor.
[2]  Cross-block borrowing (mu known): no borrowing vs A = Sigma_bt Sigma_tt^+.
[2b] A is optimal: any perturbation A' has formula MSE >= oracle MSE.
[2c] Plug-in ridge estimate of A at several n_fit (ratio to oracle).
[3]  Equal-compute crossover: top-only vs s/2 full-depth steps, EMA of the
     server average with effective sample size R = (1+beta)/(1-beta).
[4]  Heavy-ball server (Prop 7.5): stationary error b^2/h^2 + sig2/(h^2 R_HB),
     R_HB = (1-beta)(2(1+beta)-alpha h)/(alpha h (1+beta)); momentum does not
     lengthen R_HB at a fixed effective step; the crossover switches at R_HB = R*.
[5]  Finite-n plug-in borrowing (Prop 7.4): min-norm least squares risk
     (1-R2)(n-1)/(n-r-1) tr Sigma_bb (n >= r+2) and the n <= r-2 formula;
     the guard: borrowing helps iff R2 > r/(n-1).
[6]  Thm 7.1': no rule using all reports (nonlinear fits included) beats
     tr Sigma_{b|t} per Out client.

Only numpy is used.  Run with OMP_NUM_THREADS=1:
    cd code && OMP_NUM_THREADS=1 python3 check_07_coverage.py
"""

import os
import numpy as np

NMC = 200_000                    # MC draws for the cheap low-dimensional checks
RNG = np.random.default_rng(20261022)
LINES = []


def fmt(x):
    if isinstance(x, str):
        return x
    return f"{x:.6g}"


def emit(name, formula, mc, rel=None, ok=True, status=True, extra=""):
    """One output line: name, closed-form value, MC value, rel. error, PASS/FAIL."""
    rel_s = "      n/a" if rel is None else f"{rel:9.3e}"
    flag = "" if not status else ("  PASS" if ok else "  FAIL")
    tail = f"  {extra}" if extra else ""
    line = f"{name:<41s} form={fmt(formula):>12s} mc={fmt(mc):>12s} rel={rel_s}{flag}{tail}"
    LINES.append(line)
    print(line, flush=True)
    return ok


def rel_err(mc, form, floor_scale=0.0):
    den = max(abs(form), abs(mc), floor_scale)
    return abs(mc - form) / den if den > 0 else 0.0


# ----------------------------------------------------------------------------
# [1] coverage floor, [1b] renormalised coverage, [1c] measurement noise
# ----------------------------------------------------------------------------
def part1():
    # Random (K, n, pi). Redraw the very unlikely all-n=1 set: with n=1 the
    # renormalised estimator coincides with the floor estimator, so [1b]
    # would not test anything beyond [1a].
    while True:
        cases = []
        for i in range(5):
            K = int(RNG.integers(3, 9))        # K in 3..8
            n = int(RNG.integers(1, K))        # n in 1..K-1
            if i == 4:
                pi = np.full(K, 1.0 / K)       # the uniform-pi case
                tag = "uniform"
            else:
                pi = RNG.dirichlet(np.ones(K))
                tag = "dirichlet"
            tau2 = float(RNG.uniform(0.5, 2.0))
            cases.append((K, n, pi, tau2, tag))
        if sum(1 for c in cases if c[1] > 1) >= 2:
            break

    for K, n, pi, tau2, tag in cases:
        mask = np.zeros(K, dtype=bool)
        mask[:n] = True
        Pi_out = float(np.sum(pi[~mask]))
        mu = RNG.normal(0.0, 1e3, size=(NMC, 1))          # flat prior, sd 1e3
        beta = RNG.normal(0.0, np.sqrt(tau2), size=(NMC, K))
        g = mu + beta
        g_pi = g @ pi

        # [1] Bayes estimator = observed N + borrowed mean for Out
        g_hat = g[:, mask] @ pi[mask] + Pi_out * np.mean(g[:, mask], axis=1)
        mc = float(np.mean((g_hat - g_pi) ** 2))
        form = tau2 * (float(np.sum(pi[~mask] ** 2)) + Pi_out ** 2 / n)
        r = rel_err(mc, form)
        emit(f"[1a] floor K={K} n={n} {tag}", form, mc, r, r < 0.03)

        # [1b] renormalised coverage estimator
        Pi_N = float(np.sum(pi[mask]))
        g_hatN = (g[:, mask] @ pi[mask]) / Pi_N
        mc = float(np.mean((g_hatN - g_pi) ** 2))
        form = tau2 * (float(np.sum(pi[~mask] ** 2))
                       + Pi_out ** 2 * float(np.sum((pi[mask] / Pi_N) ** 2)))
        r = rel_err(mc, form)
        emit(f"[1b] renorm K={K} n={n} {tag}", form, mc, r, r < 0.03)

    # [1b] inequality over 2000 random cases (closed forms only)
    min_slack = np.inf
    min_slack_rel = np.inf
    min_slack_rel_n_gt1 = np.inf
    for _ in range(2000):
        K = int(RNG.integers(2, 11))
        n = int(RNG.integers(1, K))
        pi = RNG.dirichlet(np.ones(K))
        tau2 = float(RNG.uniform(0.5, 2.0))
        mask = np.zeros(K, dtype=bool)
        mask[:n] = True
        Pi_out = float(np.sum(pi[~mask]))
        Pi_N = float(np.sum(pi[mask]))
        base = float(np.sum(pi[~mask] ** 2))
        floor = tau2 * (base + Pi_out ** 2 / n)
        renorm = tau2 * (base + Pi_out ** 2 * float(np.sum((pi[mask] / Pi_N) ** 2)))
        min_slack = min(min_slack, renorm - floor)
        min_slack_rel = min(min_slack_rel, (renorm - floor) / floor)
        if n > 1:
            min_slack_rel_n_gt1 = min(min_slack_rel_n_gt1,
                                      (renorm - floor) / floor)
    emit("[1b] inequality renorm>=floor, 2000 cases",
         "floor", f"{min_slack_rel:+.2e} rel", None,
         min_slack >= -1e-12,
         extra=f"(n=1 ties; n>1 min {min_slack_rel_n_gt1:+.2e})")

    # [1c] noisy observations, variance 0.5
    K, n = 6, 3
    pi = RNG.dirichlet(np.ones(K))
    tau2 = 1.0
    mask = np.zeros(K, dtype=bool)
    mask[:n] = True
    Pi_out = float(np.sum(pi[~mask]))
    mu = RNG.normal(0.0, 1e3, size=(NMC, 1))
    beta = RNG.normal(0.0, np.sqrt(tau2), size=(NMC, K))
    g = mu + beta
    y = g + RNG.normal(0.0, np.sqrt(0.5), size=(NMC, K))
    g_hat = y[:, mask] @ pi[mask] + Pi_out * np.mean(y[:, mask], axis=1)
    mc = float(np.mean((g_hat - g @ pi) ** 2))
    floor = tau2 * (float(np.sum(pi[~mask] ** 2)) + Pi_out ** 2 / n)
    emit("[1c] noise var 0.5: MSE >= floor", floor, mc, None, mc >= floor,
         extra=f"gap={mc - floor:.3g}")


# ----------------------------------------------------------------------------
# [2] cross-block borrowing
# ----------------------------------------------------------------------------
def part2():
    K, n = 8, 4
    pi = RNG.dirichlet(np.ones(K))
    w2 = float(np.sum(pi[n:] ** 2))                    # sum_{Out} pi_k^2

    for r in (3, 16):
        M = RNG.normal(size=(16, r))
        Sig = M @ M.T
        Stt = Sig[:6, :6]
        Sbb = Sig[6:, 6:]
        Sbt = Sig[6:, :6]                              # E[b_b b_t^T], 10 x 6
        Stt_pinv = np.linalg.pinv(Stt)
        A = Sbt @ Stt_pinv
        scale = w2 * float(np.trace(Sbb))

        z = RNG.normal(size=(NMC, r))
        b = z @ M.T
        bt, bb = b[:, :6], b[:, 6:]
        mc0 = w2 * float(np.mean(np.sum(bb * bb, axis=1)))
        e = bb - bt @ A.T
        mcA = w2 * float(np.mean(np.sum(e * e, axis=1)))
        form0 = scale
        formA = w2 * float(np.trace(Sbb - Sbt @ Stt_pinv @ Sbt.T))

        r0 = rel_err(mc0, form0)
        emit(f"[2a] r={r} no-borrow", form0, mc0, r0, r0 < 0.03)
        rA = rel_err(mcA, formA, floor_scale=1e-12 * scale)
        emit(f"[2a] r={r} borrow", formA, mcA, rA, rA < 0.03)

        R2f = 1.0 - formA / form0
        R2m = 1.0 - mcA / mc0
        rR = rel_err(R2m, R2f, floor_scale=1e-12)
        emit(f"[2]  r={r} R2=1-ratio", R2f, R2m, rR, rR < 0.03)

        # [2b] optimality of A under 200 random perturbations
        worst = np.inf
        for _ in range(200):
            Ap = A + 0.1 * RNG.normal(size=A.shape)
            m = w2 * (float(np.trace(Sbb))
                      - 2.0 * float(np.sum(Ap * Sbt))
                      + float(np.trace(Ap @ Stt @ Ap.T)))
            worst = min(worst, m - formA)
        emit(f"[2b] r={r} 200 perturbations >= oracle", formA, formA + worst,
             None, worst >= -1e-9 * scale, extra=f"min excess {worst:+.2e}")

        # [2c] plug-in ridge A
        reps = 2000
        for n_fit in (3, 5, 10, 50, 500):
            vals = np.empty(reps)
            for j in range(reps):
                bf = RNG.normal(size=(n_fit, r)) @ M.T
                Xt, Y = bf[:, :6], bf[:, 6:]
                lam = 0.02 * float(np.mean(np.sum(Xt * Xt, axis=1)))
                Ah = np.linalg.solve(Xt.T @ Xt + lam * np.eye(6), Xt.T @ Y).T
                vals[j] = w2 * (float(np.trace(Sbb))
                                - 2.0 * float(np.sum(Ah * Sbt))
                                + float(np.trace(Ah @ Stt @ Ah.T)))
            m = float(np.mean(vals))
            ratio_nb = m / form0
            if formA > 1e-10 * scale:
                ratio_s = f"{m / formA:.3f}"
            else:
                ratio_s = "inf(oracle=0)"
            line = (f"[2c] r={r:<2d} n_fit={n_fit:<3d} plugin_MSE={m:.6g}"
                    f"  oracle_MSE={formA:.3g}  ratio_to_oracle={ratio_s}"
                    f"  plugin/no_borrow={ratio_nb:.3f}")
            LINES.append(line)
            print(line, flush=True)


# ----------------------------------------------------------------------------
# [3] equal-compute crossover
# ----------------------------------------------------------------------------
def ema_mse(var_round, beta, chains=256, T=20000, burn=2000):
    """Stationary mean square of an EMA of iid N(0, var_round) noise."""
    e = RNG.normal(0.0, np.sqrt(var_round), size=(chains, T))
    m = np.zeros(chains)
    for t in range(burn):
        m = beta * m + (1.0 - beta) * e[:, t]
    acc = np.zeros(chains)
    for t in range(burn, T):
        m = beta * m + (1.0 - beta) * e[:, t]
        acc += m * m
    return float(np.mean(acc) / (T - burn))


def part3():
    D_low = D_top = 64.0
    v = v_low = 1.0
    tau2_low = 0.05
    s = 2.0
    # full better iff 2(D_low v_low + D_top v) < s R D_low tau2_low + D_top v
    Rstar = (2.0 * D_low * v_low + D_top * v) / (s * D_low * tau2_low)
    emit("[3] closed-form crossover R*", Rstar, "n/a", None, True,
         extra="(full better iff R > R*)")

    for beta in (0.0, 0.5, 0.8, 0.9, 0.95, 0.99):
        R = (1.0 + beta) / (1.0 - beta)
        top_form = D_low * tau2_low + D_top * v / (s * R)
        full_form = (D_low * v_low + D_top * v) * 2.0 / (s * R)
        top_sim = D_low * tau2_low + ema_mse(D_top * v / s, beta)
        full_sim = (ema_mse(2.0 * D_top * v / s, beta)
                    + ema_mse(2.0 * D_low * v_low / s, beta))
        sign_ok = (full_sim < top_sim) == (R > Rstar)
        r = max(rel_err(top_sim, top_form), rel_err(full_sim, full_form))
        emit(f"[3] beta={beta:.2f} R={R:.4g}",
             f"top {top_form:.4g} full {full_form:.4g}",
             f"top {top_sim:.4g} full {full_sim:.4g}", r, sign_ok,
             extra="top<full" if top_sim < full_sim else "full<top")


# ----------------------------------------------------------------------------
# [4] heavy-ball server: stationary error and the crossover in terms of R_HB
# ----------------------------------------------------------------------------
def hb_stationary(alpha, beta, h, bias, sig2, chains=4000, T=6000, burn=3000):
    """Heavy ball x+ = x - alpha*(h x + bias + xi) + beta*(x - x_prev), x* = 0: mean square of x after burn-in."""
    x = np.zeros(chains)
    xp = np.zeros(chains)
    acc = 0.0
    for t in range(T):
        g = h * x + bias + RNG.normal(0.0, np.sqrt(sig2), size=chains)
        x, xp = x - alpha * g + beta * (x - xp), x
        if t >= burn:
            acc += float(np.mean(x * x))
    return acc / (T - burn)


def r_hb(alpha, beta, h):
    """Averaging horizon of heavy ball: stationary noise error = sig2 / (h^2 R_HB)."""
    return (1 - beta) * (2 * (1 + beta) - alpha * h) / (alpha * h * (1 + beta))


def part4():
    h, bias, sig2 = 1.0, 0.05, 1.0
    for alpha, beta in ((0.05, 0.0), (0.05, 0.5), (0.05, 0.9), (0.005, 0.9), (0.2, 0.5), (0.5, 0.0)):
        form = bias ** 2 / h ** 2 + sig2 * alpha * (1 + beta) / (h * (1 - beta) * (2 * (1 + beta) - alpha * h))
        mc = hb_stationary(alpha, beta, h, bias, sig2)
        r = rel_err(mc, form)
        emit(f"[4a] HB a={alpha} b={beta} R_HB={r_hb(alpha, beta, h):.4g}", form, mc, r, r < 0.03)
    # same effective step alpha/(1-beta) = 0.1: R_HB ~ 2/(0.1 h) = 20 whatever beta
    for beta in (0.0, 0.5, 0.9):
        emit(f"[4b] a_eff=0.1 b={beta}: R_HB", 20.0, r_hb(0.1 * (1 - beta), beta, 1.0),
             rel_err(r_hb(0.1 * (1 - beta), beta, 1.0), 20.0), r_hb(0.1 * (1 - beta), beta, 1.0) <= 20.0 + 1e-9,
             extra="(<= 2/(a_eff h); momentum does not lengthen it)")
    # crossover: one weak client (pi = 1 after scaling), D_low = D_top = 1 per coordinate pair
    D_low, D_top, v_low, v_top, tau2_low, s = 1.0, 1.0, 1.0, 1.0, 0.05, 2.0
    Rstar = (2 * D_low * v_low + D_top * v_top) / (s * D_low * tau2_low)
    emit("[4c] crossover R* (same formula, R = R_HB)", Rstar, "n/a", None, True)
    for alpha, beta in ((0.4, 0.5), (0.2, 0.0), (0.08, 0.0), (0.05, 0.0), (0.02, 0.9), (0.005, 0.9), (0.002, 0.9)):
        R = r_hb(alpha, beta, h)
        top = D_low * hb_stationary(alpha, beta, h, np.sqrt(tau2_low), 0.0, chains=200) + \
            D_top * hb_stationary(alpha, beta, h, 0.0, v_top / s)
        full = D_low * hb_stationary(alpha, beta, h, 0.0, 2 * v_low / s) + \
            D_top * hb_stationary(alpha, beta, h, 0.0, 2 * v_top / s)
        emit(f"[4c] a={alpha} b={beta} R_HB={R:.4g}", "full<top" if R > Rstar else "top<full",
             "full<top" if full < top else "top<full", None, (full < top) == (R > Rstar),
             extra=f"MSE top {top:.4g} full {full:.4g}")


# ----------------------------------------------------------------------------
# [5] finite-n plug-in borrowing (min-norm least squares, Gaussian design)
# ----------------------------------------------------------------------------
def part5():
    D_t, D_b, r, se2 = 20, 15, 6, 0.3
    Phi = np.linalg.qr(RNG.normal(size=(D_t, r)))[0]               # rank-r top-block heterogeneity
    Bm = RNG.normal(size=(D_b, r)) * 0.5
    trS = float(np.sum(Bm ** 2)) + D_b * se2                        # tr Sigma_bb
    one_m_R2 = D_b * se2 / trS
    reps = 20000
    for n in (2, 3, 4, 8, 10, 12, 30):
        err = np.empty(reps)
        for j in range(reps):
            U = RNG.normal(size=(r, n))
            X, Z = Phi @ U, Bm @ U + RNG.normal(0.0, np.sqrt(se2), size=(D_b, n))
            u0 = RNG.normal(size=r)
            z0 = Bm @ u0 + RNG.normal(0.0, np.sqrt(se2), size=D_b)
            err[j] = float(np.sum((z0 - Z @ (np.linalg.pinv(X) @ (Phi @ u0))) ** 2))
        mc = float(np.mean(err))
        if n >= r + 2:
            form = one_m_R2 * trS * (n - 1) / (n - r - 1)
            tag = f"(1-R2)(n-1)/(n-r-1)"
        elif n <= r - 2:
            form = float(np.sum(Bm ** 2)) * (1 - n / r) + D_b * se2 * (1 + n / (r - n - 1))
            tag = "|B|^2(1-n/r)+tr(Se)(r-1)/(r-n-1)"
        else:
            form, tag = np.inf, "interpolation peak (n in r-1..r+1)"
        ok = True if not np.isfinite(form) else rel_err(mc, form) < 0.05
        emit(f"[5a] n={n} r={r} {tag}", form, mc, None if not np.isfinite(form) else rel_err(mc, form), ok,
             extra=f"no-borrow {trS:.4g}; borrow helps: {mc < trS}")
    # guard threshold for n >= r+2: borrowing beats no borrowing iff R^2 > r/(n-1)
    worst = 0
    for _ in range(2000):
        n, rr = int(RNG.integers(3, 40)), int(RNG.integers(1, 10))
        if n < rr + 2:
            continue
        R2 = float(RNG.uniform(0, 1))
        worst += ((1 - R2) * (n - 1) / (n - rr - 1) < 1) != (R2 > rr / (n - 1))
    emit("[5b] borrow iff R2 > r/(n-1) (2000 cases)", 0, worst, None, worst == 0, extra="mismatches")


# ----------------------------------------------------------------------------
# [6] all-rules floor: no rule using every report beats sum_Out pi^2 tr Sigma_{b|t}
# ----------------------------------------------------------------------------
def part6():
    D_t, D_b = 3, 2
    M = RNG.normal(size=(D_t + D_b, 4))
    Sig = M @ M.T + 0.2 * np.eye(D_t + D_b)
    Stt, Sbt, Sbb = Sig[:D_t, :D_t], Sig[D_t:, :D_t], Sig[D_t:, D_t:]
    cond = float(np.trace(Sbb - Sbt @ np.linalg.solve(Stt, Sbt.T)))
    L_ = np.linalg.cholesky(Sig)
    tr_x = RNG.normal(size=(NMC, D_t + D_b)) @ L_.T
    te_x = RNG.normal(size=(NMC, D_t + D_b)) @ L_.T

    def feats(x, deg):
        cols = [np.ones(len(x))] + [x[:, i] for i in range(D_t)]
        if deg >= 2:
            cols += [x[:, i] * x[:, j] for i in range(D_t) for j in range(i, D_t)]
        if deg >= 3:
            cols += [x[:, i] ** 3 for i in range(D_t)] + [np.tanh(x[:, i]) for i in range(D_t)]
        return np.stack(cols, 1)
    emit("[6] all-rules floor tr Sigma_{b|t} (oracle linear)", cond,
         float(np.mean(np.sum((te_x[:, D_t:] - te_x[:, :D_t] @ np.linalg.solve(Stt, Sbt.T)) ** 2, 1))),
         None, True)
    for deg in (1, 2, 3):
        Ftr, Fte = feats(tr_x[:, :D_t], deg), feats(te_x[:, :D_t], deg)
        W = np.linalg.lstsq(Ftr, tr_x[:, D_t:], rcond=None)[0]
        mc = float(np.mean(np.sum((te_x[:, D_t:] - Fte @ W) ** 2, 1)))
        emit(f"[6] nonlinear rule, feature degree {deg}", cond, mc, None, mc >= cond * (1 - 0.01),
             extra=f"excess {mc / cond - 1:+.2e}")


def main():
    LINES.append("check_07_coverage.py -- numpy only, 200k MC draws (unless noted)")
    LINES.append("seed=20261022")
    part1()
    part2()
    part3()
    part4()
    part5()
    part6()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "results", "check_07_coverage.txt")
    with open(out, "w") as f:
        f.write("\n".join(LINES) + "\n")
    print(f"\nsaved: {out}")


if __name__ == "__main__":
    main()
