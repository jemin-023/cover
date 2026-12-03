"""m0sim.py - compact literal M0 Monte Carlo (local SGD on quadratics, diagonal curvature) with the GPT-2 participation /
step / crash law of code/lm/fedlora.py and the server rules of code/lm/dc_arms.py (FedNova-uniform, clip_reports per
block, heavy ball, -rtr2-r0 robust trust region, FedAvg-n). Exploratory, seeds >= 20000. Written for the method audit;
independent of swarm/conductor2/qsim.py (which has 1 coordinate per block, so it cannot model the norm-based clip).

Model: 2 blocks (top: DT coords, lower: DL coords). Client optimum th_k = c + o_k, gradient-unit offset var t2, mean
mu2, per-step minibatch noise var s2 (X-world values of qsim.WORLDS, lower block). Curvature h_i per coordinate,
lr0*h log-uniform in [XLO, XHI] (GPT-2 is strongly saturated: measured phi_40 ~ .05 at start, WORKLOG 11-22).
"""
import numpy as np
K = 5
TAU = np.array([40, 20, 10, 4, 2]); WEAK = np.array([0, 0, 0, 1, 1], bool)
AVAIL = np.array([1.0, .9, .8, .6, .5]); MIDDROP = np.array([0, .05, .1, .3, .3])
C_RATIO = 0.7035458360522266
PI = np.full(K, 0.2)


class World:
    def __init__(self, S, seed, DT=8, DL=32, t2=0.97, mu2=0.49, s2=1.0, XLO=0.02, XHI=1.0, lr0=0.2, off_scale=None,
                 n=(2000, 800, 600, 400, 200)):
        rng = np.random.default_rng([seed, 1])
        self.S, self.D, self.DT = S, DT + DL, DT
        self.blocks = [np.arange(DT), np.arange(DT, DT + DL)]          # 0 = top, 1 = lower
        x = np.exp(rng.uniform(np.log(XLO), np.log(XHI), (S, self.D)))
        self.h = x / lr0
        osc = np.ones(K) if off_scale is None else np.asarray(off_scale, float)
        self.c = rng.standard_normal((S, 1, self.D)) * np.sqrt(mu2) / self.h[:, None, :]
        self.o = rng.standard_normal((S, K, self.D)) * np.sqrt(t2) / self.h[:, None, :] * osc[None, :, None]
        self.th = self.c + self.o
        self.s2 = s2
        self.n = np.asarray(n, float)
        self.thstar = (PI[None, :, None] * self.th).sum(1)

    def Fk(self, theta):                      # (S,D) -> (S,K) per-client population loss
        e = theta[:, None, :] - self.th
        return 0.5 * (self.h[:, None, :] * e * e).sum(2)


def schedule(S, T, seed, arm, absent=None):
    """steps (S,T,K) and lowest block (0 = full depth, 1 = top only) per the run_ref rules; absent: list of
    (k, t0, t1) forced absences (dropout scenarios)."""
    rng = np.random.default_rng([seed, 2])
    present = rng.random((S, T, K)) < AVAIL
    drop = rng.random((S, T, K)) < MIDDROP
    frac = rng.random((S, T, K)); U = rng.random((S, T, K))
    if absent:
        for k, t0, t1 in absent:
            present[:, t0:t1, k] = False
    s = np.broadcast_to(TAU, (S, T, K)).copy()
    top = np.zeros((S, T, K), bool)
    if arm.startswith("COVER"):
        s = np.where(WEAK, (C_RATIO * TAU + U).astype(int), s)
    else:
        top[:] = WEAK
    s = np.where(present, s, 0)
    crashed = drop & (s > 0)
    s = np.where(crashed, (frac * s).astype(int), s)
    if arm == "FedAvg-n":
        s = np.where(crashed, 0, s)
    return s, top


def run(W, arm, seed, T=40, lr0=0.2, decay=20.0, hp=(1.0, 0.5), kappa=2.0, absent=None, noise=1.0,
        perturb=None, log=False, equal_steps=None, full_part=False, acap=None):
    """arm: FedAvg-n | FedNova-clip | COVER | COVER-clip | COVER-rtr2-r0-clip (kappa = clip factor).
    perturb: (k, eps, v) adds eps*v (S,D) to client k's optimum (for finite-difference influence).
    Returns dict with theta trajectory mean of t in last 10 rounds, per-round shares etc."""
    S, D = W.S, W.D
    th_k = W.th.copy()
    if perturb is not None:
        k, eps, v = perturb
        th_k[:, k, :] += eps * v
    steps, top = schedule(S, T, seed, arm, absent)
    if equal_steps is not None:
        steps = np.where(steps > 0, equal_steps, 0); top[:] = False
    if full_part:
        steps = np.broadcast_to(TAU if equal_steps is None else np.full(K, equal_steps), (S, T, K)).copy(); top[:] = False
    rng = np.random.default_rng([seed, 9])
    theta = np.zeros((S, D)); buf = np.zeros((S, D))
    clip = "clip" in arm; rtr = "rtr" in arm; naive = arm == "FedAvg-n"
    eta_s, beta = (1.0, 0.0) if naive else hp
    tau_eff = float(PI @ TAU)
    hist = [[] for _ in range(S)]
    shares = np.full((T, S, K), np.nan); nrep = np.zeros((T, S), int); dn = np.zeros((T, S))
    acc_ratio = np.full((T, S), np.nan); stepn = np.zeros((T, S))
    tail = np.zeros((S, D)); ntail = 0
    mask_top = np.zeros(D, bool); mask_top[W.blocks[0]] = True
    for t in range(T):
        lr = lr0 / (1 + t / decay)
        a = steps[:, t, :]                                         # (S,K)
        amax = int(a.max()) if a.size else 0
        x = np.repeat(theta[:, None, :], K, 1)
        trained = np.where(top[:, t, :, None], mask_top[None, None, :], True)    # (S,K,D)
        for i in range(amax):
            act = (a > i)[:, :, None] & trained
            g = W.h[:, None, :] * (x - th_k) + noise * np.sqrt(W.s2) * rng.standard_normal((S, K, D))
            x = np.where(act, x - lr * g, x)
        raw = x - theta[:, None, :]                                # (S,K,D), 0 where not trained
        rep = np.where(a[:, :, None] > 0, -raw / (lr * np.maximum(a, 1)[:, :, None]), 0.0)
        repmask = (a[:, :, None] > 0) & trained                    # who reports which coordinate
        C = np.zeros((S, K, D)); has = np.zeros((S, D), bool)
        rep_min2 = np.zeros(S)
        for b in W.blocks:
            m = repmask[:, :, b[0]]                                # (S,K) reporters of block b
            has[:, b] = m.any(1)[:, None]
            if naive:
                w = np.where(m, W.n[None, :], 0.0); w = w / np.maximum(w.sum(1, keepdims=True), 1e-300)
                C[:, :, b] = w[:, :, None] * raw[:, :, b]
                continue
            w = np.where(m, PI[None, :], 0.0); w = w / np.maximum(w.sum(1, keepdims=True), 1e-300)
            y = rep[:, :, b]
            nrm = np.sqrt((y ** 2).sum(2))                         # (S,K)
            if clip:
                med = np.nanmedian(np.where(m, nrm, np.nan), axis=1)
                med = np.where(np.isfinite(med), med, 0.0)
                cf = np.where(m, np.minimum(1.0, kappa * med[:, None] / np.maximum(nrm, 1e-30)), 0.0)
                y = y * cf[:, :, None]
                nrm = nrm * cf
            if acap is not None:                                   # proposed fix: cap the server amplification
                A = w * tau_eff / np.maximum(a, 1)                     # applied = A * c * raw  (identity, S6)
                gk = np.where(m, np.minimum(1.0, acap / np.maximum(A, 1e-30)), 0.0)
                y = y * gk[:, :, None]; nrm = nrm * gk
            rep_min2 += np.where(m.any(1), np.where(m, nrm ** 2, np.inf).min(1), 0.0)
            C[:, :, b] = w[:, :, None] * y
        Delta = C.sum(1)
        d2 = (Delta ** 2).sum(1)
        R = (a > 0)
        nrep[t] = R.sum(1); dn[t] = np.sqrt(d2)
        sh = (C * Delta[:, None, :]).sum(2) / np.maximum(d2, 1e-300)[:, None]
        shares[t] = np.where(R & (d2[:, None] > 0), sh, np.nan)
        th_old = theta
        if naive:
            upd = Delta
            theta = theta + np.where(has, upd, 0.0)
        else:
            delta = -lr * tau_eff * Delta
            nb = np.where(has, beta * buf + delta, buf)
            f = np.ones(S)
            if rtr:
                un = eta_s * np.sqrt((np.where(has, nb, 0.0) ** 2).sum(1))
                for s_ in range(S):
                    if not has[s_].any():
                        continue
                    if hist[s_]:
                        ref = float(np.median(hist[s_][-5:]))
                    else:
                        ref = eta_s * lr * tau_eff * np.sqrt(rep_min2[s_])
                    capped = False
                    if ref > 0 and un[s_] > 2 * ref:
                        accv = max((2 * ref) ** 2 / un[s_], ref); f[s_] = accv / un[s_]; capped = True
                    hist[s_].append(ref if capped else un[s_])
                    acc_ratio[t, s_] = f[s_]
            nb = np.where(has, f[:, None] * nb, buf)
            theta = theta + np.where(has, eta_s * nb, 0.0)
            buf = nb
        stepn[t] = np.sqrt(((theta - th_old) ** 2).sum(1))
        if t >= T - 10:
            tail += theta; ntail += 1
    return dict(theta=theta, tail=tail / ntail, shares=shares, nrep=nrep, dn=dn, steps=steps, acc_ratio=acc_ratio, stepn=stepn)


def rho(out):
    """analyze_lm10.rho (absent = 0) and dashboard pull (reported rounds only), per seed then averaged; (K,) arrays."""
    sh, n = out["shares"], out["nrep"]
    valid = n > 0
    s0 = np.where(np.isnan(sh), 0.0, sh)
    f = np.where(valid, 1.0 / np.maximum(n, 1), 0.0)
    rho_ = (s0.sum(0) / valid.sum(0)[:, None]) / (f.sum(0) / valid.sum(0))[:, None]      # (S,K)
    rep = ~np.isnan(sh)
    pull = np.where(rep, sh, 0).sum(0) / np.maximum(np.where(rep, f[:, :, None], 0).sum(0), 1e-12)
    pull = np.where(rep.sum(0) > 0, pull, np.nan)
    return np.nanmean(rho_, 0), np.nanmean(pull, 0)


def influence(W, arm, seed, eps=0.05, dirs="all", **kw):
    """Finite-difference fixed-point weights omega_k = <E theta_tail(+eps v_k) - E theta_tail(-eps v_k), v> / (2 eps |v|^2)
    with common random numbers (same seed). v: Gaussian in optimum units (1/h scaled), restricted to coords 'dirs'
    ('stiff': lr0 h >= .3; 'flat': lr0 h <= .08; 'all'). Normalised omega/sum(omega) and the raw sum are returned."""
    rng = np.random.default_rng([seed, 77])
    x = W.h * 0.2
    sel = {"all": np.ones_like(x, bool), "stiff": x >= 0.3, "flat": x <= 0.08}[dirs]
    v = rng.standard_normal((W.S, W.D)) / W.h * sel
    om = np.zeros(K)
    for k in range(K):
        p = run(W, arm, seed, perturb=(k, eps, v), **kw)["tail"]
        m = run(W, arm, seed, perturb=(k, -eps, v), **kw)["tail"]
        om[k] = ((p - m) * v).sum() / (2 * eps * (v * v).sum())
    return om / om.sum(), om.sum()
