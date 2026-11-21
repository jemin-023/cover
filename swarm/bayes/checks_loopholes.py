"""checks_loopholes.py -- numpy checks of every closed form in REPORT.md Part A (loophole map) and Part B (normal-means
proxy for the shrinkage rules).  Exploratory seeds >= 6000.  Run:  python checks_loopholes.py  (about a minute, CPU)."""
import numpy as np
from scipy.optimize import nnls

R = lambda s: np.random.default_rng(s)
out = []
def rep(tag, a, b, tol):
    ok = abs(a - b) <= tol * max(abs(b), 1e-12)
    out.append(ok)
    print(f"[{'OK ' if ok else 'BAD'}] {tag}: {a:.5g} vs {b:.5g} (rel tol {tol})")


# ---------------- L0: orthogonality identity; a misspecified Bayesian pays floor + ||E_Q[U|Y] - E_P[U|Y]||^2
def check_L0():
    rng = R(6000); n = 400_000
    # true law: U = 0.8 Y + e, Y ~ N(0,1), e ~ N(0, 0.36) (floor 0.36). Server prior Q believes U = 0.5 Y + e'.
    Y = rng.standard_normal(n); U = 0.8 * Y + 0.6 * rng.standard_normal(n)
    risk_Q = np.mean((U - 0.5 * Y) ** 2)
    rep("L0 misspecified posterior mean risk = floor + E(0.3Y)^2", risk_Q, 0.36 + 0.09, 0.01)
    risk_P = np.mean((U - 0.8 * Y) ** 2)
    rep("L0 correct posterior mean attains the floor", risk_P, 0.36, 0.01)


# ---------------- L0c: uncorrelated but mean-dependent: Schur/linear floor beaten by the nonlinear posterior mean
def check_L0c():
    rng = R(6001); n = 400_000; se2 = 0.1
    x = rng.standard_normal(n); z = (x ** 2 - 1) / np.sqrt(2) + np.sqrt(se2) * rng.standard_normal(n)
    c = np.cov(x, z)
    lin_floor = c[1, 1] - c[0, 1] ** 2 / c[0, 0]
    rep("L0c linear (Schur) floor = Var z = 1 + se2", lin_floor, 1 + se2, 0.01)
    rep("L0c nonlinear posterior mean risk = se2", np.mean((z - (x ** 2 - 1) / np.sqrt(2)) ** 2), se2, 0.02)
    # scale coupling: z = |x| w, w ~ N(0,1) indep.  E[z|x] = 0 -> no gain for any estimator
    w = rng.standard_normal(n); z2 = np.abs(x) * w
    # best nonlinear predictor from x: fit a rich polynomial in x and |x| -> residual must stay ~ Var z2 = 1
    F = np.stack([x ** k for k in range(7)] + [np.abs(x) ** k for k in (1, 3, 5)], 1)
    coef, *_ = np.linalg.lstsq(F, z2, rcond=None)
    rep("L0c scale coupling: rich nonlinear predictor residual = Var z (no gain)", np.mean((z2 - F @ coef) ** 2),
        np.var(z2), 0.01)


# ---------------- L2: hierarchical domain prior; posterior variance of a weak client's lower offset
def L2_formula(Gam, Sig_eta, n, it, ib):
    """beta_k = gamma_d + eta_k; weak client k observes its top block (indices it); n strong clients in its domain
    observe everything. Returns tr Cov(beta_{k,b} | obs)."""
    if n > 0:
        Pn = Gam - Gam @ np.linalg.solve(Gam + Sig_eta / n, Gam)
    else:
        Pn = Gam
    C = Pn + Sig_eta
    Cbb, Cbt, Ctt = C[np.ix_(ib, ib)], C[np.ix_(ib, it)], C[np.ix_(it, it)]
    return np.trace(Cbb - Cbt @ np.linalg.solve(Ctt, Cbt.T))


def check_L2():
    rng = R(6002); dt, db = 2, 3; dd = dt + db
    it, ib = np.arange(dt), np.arange(dt, dd)
    A = rng.standard_normal((dd, dd)); Gam = A @ A.T / dd               # between-domain (transferable + map) part
    B = rng.standard_normal((dd, dd)); Sig = 0.3 * B @ B.T / dd          # within-domain part
    N = 300_000
    for n in (0, 1, 3, 10):
        g = rng.multivariate_normal(np.zeros(dd), Gam, N)
        bk = g + rng.multivariate_normal(np.zeros(dd), Sig, N)
        feats = [bk[:, it]]
        for j in range(n):
            feats.append(g + rng.multivariate_normal(np.zeros(dd), Sig, N))
        X = np.concatenate(feats, 1)
        coef, *_ = np.linalg.lstsq(X, bk[:, ib], rcond=None)
        mc = np.mean(np.sum((bk[:, ib] - X @ coef) ** 2, 1))
        rep(f"L2 hierarchical floor, n_d={n} strong clients in the weak client's domain", mc,
            L2_formula(Gam, Sig, n, it, ib), 0.02)
    full = np.trace(Gam[np.ix_(ib, ib)] + Sig[np.ix_(ib, ib)])
    lim = L2_formula(np.zeros_like(Gam), Sig, 1, it, ib) if False else \
        np.trace(Sig[np.ix_(ib, ib)] - Sig[np.ix_(ib, it)] @ np.linalg.solve(Sig[np.ix_(it, it)], Sig[np.ix_(it, ib)]))
    rep("L2 n_d -> inf limit equals the within-domain Schur complement", L2_formula(Gam, Sig, 10 ** 7, it, ib), lim,
        1e-4)
    print(f"      (prior tr {full:.4f}; unseen r = {L2_formula(Gam, Sig, 0, it, ib)/full:.3f};"
          f" within r = {lim/full:.3f})")


# ---------------- L3: temporal persistence, AR(1) offsets, one noisy lower report Delta rounds ago
def check_L3():
    rng = R(6003); N = 400_000; tau2, rho, v = 1.0, 0.9, 0.2
    for Dl in (1, 5, 20):
        b0 = np.sqrt(tau2) * rng.standard_normal(N)
        obs = b0 + np.sqrt(v) * rng.standard_normal(N)
        b = b0.copy()
        for _ in range(Dl):
            b = rho * b + np.sqrt(tau2 * (1 - rho ** 2)) * rng.standard_normal(N)
        c = np.cov(obs, b)
        mc = c[1, 1] - c[0, 1] ** 2 / c[0, 0]
        rep(f"L3 AR(1) posterior var, Delta={Dl}", mc, tau2 - rho ** (2 * Dl) * tau2 ** 2 / (tau2 + v), 0.02)


# ---------------- L4: deep linear net -- top-block gradients along a trajectory identify the lower gradient
def dl_maps(d, mh, o, pts, A1=None, A2=None):
    """Linear maps from u = (Sigma (d x d, symmetric, all entries), C (o x d)) to top/lower gradients.
    Returns (Lobs stacked over query points, function giving the target map at a point)."""
    nS, nC = d * d, o * d
    def grads_map(W1, W2):
        Lt, Lb = [], []
        for idx in range(nS + nC):
            u = np.zeros(nS + nC); u[idx] = 1.0
            S = u[:nS].reshape(d, d); S = (S + S.T) / 2; C = u[nS:].reshape(o, d)
            M = W2 @ W1 @ S - C
            G2 = M @ W1.T; G1 = W2.T @ M
            if A2 is not None:
                G2 = G2 @ A2.T; G1 = G1 @ A1.T
            Lt.append(G2.ravel()); Lb.append(G1.ravel())
        return np.array(Lt).T, np.array(Lb).T
    Lobs = np.concatenate([grads_map(*p)[0] for p in pts], 0)
    return Lobs, grads_map


def identifiable(Lobs, Ltar):
    """target map rows in the row space of Lobs  <=>  Ltar = K Lobs for some K."""
    K, *_ = np.linalg.lstsq(Lobs.T, Ltar.T, rcond=None)
    return np.linalg.norm(Lobs.T @ K - Ltar.T) / max(np.linalg.norm(Ltar), 1e-12), K.T


def check_L4():
    rng = R(6004); d, mh, o = 5, 2, 3
    W1t, W2t = rng.standard_normal((mh, d)), rng.standard_normal((o, mh))     # target point
    for m, vary_W1 in ((1, True), (3, False), (12, False), (3, True), (12, True)):
        pts = []
        for s in range(m):
            W1 = W1t + (0.5 * rng.standard_normal((mh, d)) if vary_W1 else 0)
            W2 = W2t + 0.5 * rng.standard_normal((o, mh))
            pts.append((W1, W2))
        Lobs, gm = dl_maps(d, mh, o, pts)
        Ltar = gm(W1t, W2t)[1]
        res, K = identifiable(Lobs, Ltar)
        print(f"      L4 deep linear: {m:2d} top queries, W1 {'varies' if vary_W1 else 'fixed '} -> "
              f"relative unexplained part of the lower-gradient map {res:.2e}")
        if m == 12 and vary_W1:
            # concrete client: recover its lower gradient exactly from its top gradients
            S = rng.standard_normal((d, d)); S = S @ S.T / d; C = rng.standard_normal((o, d))
            u = np.concatenate([S.ravel(), C.ravel()])
            pred = K @ (Lobs @ u); true = Ltar @ u
            rep("L4 exact recovery of a client's lower gradient from 12 top-only queries (error)",
                np.linalg.norm(pred - true) + 1.0, 1.0, 1e-8)
            out.append(res < 1e-8)
        if m == 12 and not vary_W1:
            out.append(res > 1e-3)           # NOT identifiable when the lower block never moves
    # FFA-LoRA version: W_l = W_l^0 + B_l A_l, A frozen rank r; weak client sees grad wrt B2 only
    r = 1
    A1, A2 = rng.standard_normal((r, d)), rng.standard_normal((r, mh))
    W10, W20 = rng.standard_normal((mh, d)), rng.standard_normal((o, mh))
    for m in (5, 40):
        pts = [(W10 + rng.standard_normal((mh, r)) @ A1, W20 + rng.standard_normal((o, r)) @ A2) for _ in range(m)]
        Lobs, gm = dl_maps(d, mh, o, pts, A1, A2)
        Ltar = gm(*pts[-1])[1]
        res, _ = identifiable(Lobs, Ltar)
        print(f"      L4 FFA-LoRA rank {r}: {m:2d} top-B queries -> unexplained part of lower-B gradient map {res:.2e}")


# ---------------- L5: label shift -- the top gradient reveals the label histogram, hence the lower gradient
def net_grads(W1, W2, X, Y, C):
    H = np.tanh(X @ W1.T); Z = H @ W2.T; Z -= Z.max(1, keepdims=True)
    P = np.exp(Z); P /= P.sum(1, keepdims=True)
    D2 = P.copy(); D2[np.arange(len(Y)), Y] -= 1
    g2 = D2.T @ H / len(Y)
    D1 = (D2 @ W2) * (1 - H ** 2)
    g1 = D1.T @ X / len(Y)
    return g2.ravel(), g1.ravel()


def check_L5():
    rng = R(6005); p, hdim, C = 8, 6, 4
    W1 = 0.5 * rng.standard_normal((hdim, p)); W2 = 0.5 * rng.standard_normal((C, hdim))
    means = 1.0 * rng.standard_normal((C, p))
    def sample(cls_probs, n, shift=None):
        Y = rng.choice(C, n, p=cls_probs)
        X = means[Y] + rng.standard_normal((n, p)) + (0 if shift is None else shift)
        return X, Y
    # server's public class-conditional gradients (n_pub per class)
    npub = 40_000
    Mt, Mb = [], []
    for y in range(C):
        X = means[y] + rng.standard_normal((npub, p)); g2, g1 = net_grads(W1, W2, X, np.full(npub, y), C)
        Mt.append(g2); Mb.append(g1)
    Mt, Mb = np.array(Mt).T, np.array(Mb).T
    for world in ("label shift", "covariate shift"):
        errs, var = [], []
        G1s = []
        for k in range(300):
            pk = rng.dirichlet(0.5 * np.ones(C))
            shift = None if world == "label shift" else 0.8 * rng.standard_normal(p)
            X, Y = sample(pk, 20_000, shift)
            g2, g1 = net_grads(W1, W2, X, Y, C)
            phat, _ = nnls(Mt, g2)
            errs.append(np.sum((Mb @ phat - g1) ** 2)); G1s.append(g1)
        G1s = np.array(G1s)
        prior = np.mean(np.sum((G1s - G1s.mean(0)) ** 2, 1))
        r = np.mean(errs) / prior
        print(f"      L5 {world}: residual ratio r = E|g_low - M_b p_hat|^2 / Var(g_low) = {r:.4f}")
        out.append(r < 0.05 if world == "label shift" else r > 0.3)


# ---------------- L7: Gaussian prior on mu -- Bayes risk of the mean term, and the sup risk of the Bayes rule
def check_L7():
    rng = R(6006); n, tau2, s02, Pout = 3, 1.0, 0.5, 0.4
    N = 400_000
    mu = np.sqrt(s02) * rng.standard_normal(N)
    xbar = mu + np.sqrt(tau2 / n) * rng.standard_normal(N)
    post = (n / tau2 * xbar) / (n / tau2 + 1 / s02)
    rep("L7 Bayes risk of Pi_out*mu with N(0,s0^2) prior", np.mean((Pout * (post - mu)) ** 2),
        Pout ** 2 * tau2 * s02 / (tau2 + n * s02), 0.02)
    rep("L7 flat-prior / minimax risk Pi_out^2 tau2/n", np.mean((Pout * (xbar - mu)) ** 2), Pout ** 2 * tau2 / n, 0.02)
    # frequentist risk of the Bayes rule at a fixed mu far from the prior mean exceeds the minimax value
    m = 3.0; sh = (n / tau2) / (n / tau2 + 1 / s02)
    risk_far = Pout ** 2 * (sh ** 2 * tau2 / n + (1 - sh) ** 2 * m ** 2)
    print(f"      L7 risk of the Bayes rule at mu = 3: {risk_far:.4f} > minimax {Pout**2*tau2/n:.4f}")
    out.append(risk_far > Pout ** 2 * tau2 / n)


# ---------------- N: normal-means proxy for the correction shrinkage (Lemma T3 residual), K clients, D coords
def lam_rules(dhc, V, K, D, w0=0.5):
    """dhc: (M, K, D) centred measured offsets. Returns dict rule -> lambda (M,)"""
    SS = np.sum(dhc ** 2, (1, 2)); nu = D * (K - 1)
    spread = SS / (K * D)
    outr = {"zero": np.zeros(len(SS)), "one": np.ones(len(SS))}
    t2 = np.maximum(spread - V, 0); outr["DL(08)"] = t2 / (t2 + V)
    t2c = np.maximum(spread * K / (K - 1) - V, 0); outr["DL-unbiased"] = t2c / (t2c + V)
    outr["JS+"] = np.maximum(1 - (nu - 2) * V / SS, 0)
    B = np.linspace(0.0025, 0.9975, 400)[None, :]
    u = (SS / (2 * V))[:, None]
    logL = 0.5 * nu * np.log(B) - u * B; l1 = -u[:, 0]
    mx = np.maximum(logL.max(1), l1)
    wB = np.exp(logL - mx[:, None]); sm = wB.mean(1); sp = np.exp(l1 - mx)
    lam_slab = (wB * (1 - B)).sum(1) / wB.sum(1)
    outr["HB"] = lam_slab
    ps = w0 * sp / (w0 * sp + (1 - w0) * sm); outr["BMA"] = (1 - ps) * lam_slab
    return outr


def check_N():
    rng = R(6007); K, V, M = 5, 1.0, 20_000
    print("      N: residual risk / oracle risk (oracle = tau2 V/(tau2+V)); at tau2 = 0 absolute risk (oracle 0)")
    hdr = None
    for D in (1, 16, 256):
        for r in (0.0, 0.1, 0.3, 1.0, 3.0, 10.0):
            tau2 = r * V
            d = np.sqrt(tau2) * rng.standard_normal((M, K, D)); e = np.sqrt(V) * rng.standard_normal((M, K, D))
            dc = d - d.mean(1, keepdims=True); dhc = dc + e - e.mean(1, keepdims=True)
            lams = lam_rules(dhc, V, K, D)
            orc = tau2 * V / (tau2 + V) if tau2 > 0 else 0.0
            row = {}
            for k, lam in lams.items():
                risk = np.mean(np.sum((dc - lam[:, None, None] * dhc) ** 2, (1, 2))) / (K * D) * K / (K - 1)
                row[k] = risk
            if hdr is None:
                hdr = list(row); print("      D   tau2/V  " + " ".join(f"{h:>11s}" for h in hdr))
            if tau2 > 0:
                print(f"      {D:3d} {r:6.2f}  " + " ".join(f"{row[h]/orc:11.3f}" for h in hdr))
            else:
                print(f"      {D:3d} {r:6.2f}  " + " ".join(f"{row[h]:11.4f}" for h in hdr) + "   (absolute)")
                # theorem N1: zero risk at tau2 = 0  <=>  lambda == 0 on every draw
                out.append(all((row[k] == 0.0) == bool(np.all(lams[k] == 0)) for k in row))


# ---------------- Prop W: bias-aware precision weights (closed form vs numerical constrained optimum)
def check_W():
    from scipy.optimize import minimize
    rng = R(6008)
    for trial in range(3):
        K = 5; pi = rng.dirichlet(np.ones(K)); rho2 = rng.uniform(0.01, 1); q = rng.uniform(0.01, 1, K)
        obj = lambda w: rho2 * np.sum((w - pi) ** 2) + np.sum(w ** 2 * q)
        den = 1 / (rho2 + q); half_nu = (1 - np.sum(pi * rho2 * den)) / np.sum(den)
        wc = (pi * rho2 + half_nu) * den
        num = minimize(obj, pi, constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}], tol=1e-12).x
        rep(f"Prop W closed-form weights = numerical optimum (trial {trial}, max |dw|)",
            np.max(np.abs(wc - num)) + 1.0, 1.0, 1e-5)
    # limits: rho2 -> 0 gives sample weights (prop. to 1/q); rho2 -> inf gives pi
    pi = np.full(5, .2); q = 1 / np.array([40, 20, 10, 4, 2.0])
    for rho2, target in ((1e-9, (1 / q) / np.sum(1 / q)), (1e9, pi)):
        den = 1 / (rho2 + q); hn = (1 - np.sum(pi * rho2 * den)) / np.sum(den); w = (pi * rho2 + hn) * den
        rep(f"Prop W limit rho2={rho2:g}", np.max(np.abs(w - target)) + 1.0, 1.0, 1e-6)


# ---------------- Prop B1: Kalman (static offset, flat-start memory + plug-in shrinkage) == EB-DFC with gain 1/n
def check_B1():
    rng = R(6009); tau2, s2, n = 0.3, 1.0, 12
    d = np.sqrt(tau2) * rng.standard_normal(1000); e = d[:, None] + rng.standard_normal((1000, n))
    # EB-DFC memory: gain 1/n, V = s2/n, lambda = tau2/(tau2+V)
    mem = np.zeros(1000)
    for j in range(n):
        mem += (e[:, j] - mem) / (j + 1)
    ebdfc = tau2 / (tau2 + s2 / n) * mem
    # Kalman filter with prior N(0, tau2)
    m, P = np.zeros(1000), tau2
    for j in range(n):
        kg = P / (P + s2); m = m + kg * (e[:, j] - m); P = (1 - kg) * P
    rep("Prop B1 Kalman posterior mean == EB-DFC (gain 1/n, plug-in lambda), max diff",
        np.max(np.abs(m - ebdfc)) + 1.0, 1.0, 1e-10)
    rep("Prop B1 Kalman posterior variance == lambda * s2/n", P, tau2 / (tau2 + s2 / n) * s2 / n, 1e-10)
    g = 0.05; q = g * g * s2 / (1 - g); P = 1.0
    for _ in range(2000):
        Pm = P + q; kg = Pm / (Pm + s2); P = (1 - kg) * Pm
    rep("Prop B1 steady-state Kalman gain with q = g^2 s2/(1-g) equals g", kg, g, 1e-8)


if __name__ == "__main__":
    import sys as _s
    only = _s.argv[1:]
    for f in (check_L0, check_L0c, check_L2, check_L3, check_L4, check_L5, check_L7, check_N, check_W, check_B1):
        if only and f.__name__ not in only: continue
        print(f"== {f.__name__}"); f()
    print(f"\n{sum(out)}/{len(out)} checks passed")
