"""bsim.py -- qsim (swarm/conductor2/qsim.py) generalised to D coordinates per super-block, plus Bayesian rules.

Coordinates 0..D-1 = top super-block, D..2D-1 = lower super-block.  Each coordinate is an independent copy of qsim's
coordinate for that block (same t2/s2/mu2), but participation, step counts and crashes are shared across coordinates
(as in a real network).  At D = 1 the random draws are identical to qsim (checked by `selftest`).  The metric is
divided by D, so it is in qsim's per-coordinate units and COVER's metric does not depend on D in expectation.

Why D > 1: real FFA-LoRA blocks have D_b ~ 3e4 coordinates, and a per-block heterogeneity hyperparameter tau_b^2 is
then estimated from K*D_b numbers.  qsim (D = 1) estimates it from K = 5 numbers.

Exploratory seeds >= 6000 only.
"""
import sys, os
import numpy as np
from scipy.special import gammaln

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "conductor2"))
import qsim  # noqa: E402
from qsim import GPT2, WORLDS, rule_cover  # noqa: E402,F401


class World2:
    def __init__(self, name, S, seed, h=0.6, hhet=0.0, D=1, t2scale=1.0, c=GPT2):
        W = WORLDS[name]
        rng = np.random.default_rng([seed, 1])
        K = c["K"]
        d = 2 * D
        self.name, self.S, self.K, self.c, self.D, self.d = name, S, K, c, D, d
        self.blk = np.repeat([0, 1], D)                     # block index of each coordinate
        rep = lambda v: np.repeat(np.asarray(v, float), D)
        self.t2 = rep(W["t2"]) * t2scale
        self.h = h * np.exp(hhet * rng.standard_normal((S, K, d)))
        off = rng.standard_normal((S, K, d)) * np.sqrt(self.t2) / h
        cc = rng.standard_normal((S, 1, d)) * np.sqrt(rep(W["mu2"])) / h
        self.th = cc + off
        self.s2 = rep(W["s2"])
        pi = c["pi"]
        hp = np.einsum("k,skd->sd", pi, self.h)
        self.thstar = np.einsum("k,skd,skd->sd", pi, self.h, self.th) / hp
        self.Fstar = self.F(self.thstar)

    def F(self, th):
        e = th[:, None, :] - self.th
        return 0.5 * np.einsum("k,skd,skd->s", self.c["pi"], self.h, e * e) / self.D


def run(world, rule, alloc="cover", lr0=0.2, decay=20.0, eta_s=1.0, beta=0.5, T=40, seed=0, evals=(25, 30, 35, 40),
        corr=None, rule_kw=None, avg=None):
    """Literal MC, code-identical to qsim.run (minus nsteps/full_part/noise_scale options) for d coordinates.
    avg: if set, the server outputs (and is evaluated at) thbar <- (1-avg) thbar + avg theta after every round (the
    steady-state Kalman filter for theta* under a random-walk drift model); avg=None evaluates theta itself."""
    c, S, K, d = world.c, world.S, world.K, world.d
    rng = np.random.default_rng([seed, 7])
    pi, p, q, s, weak, rho = c["pi"], c["p"], c["q"], c["s"], c["weak"], c["rho"]
    tau_eff = float(pi @ s)
    th = np.zeros((S, d)); m = np.zeros((S, d)); thbar = np.zeros((S, d))
    state = {}
    rec = {}
    sd = np.sqrt(world.s2)
    lowmask = world.blk == 1
    for t in range(T + 1):
        if t in evals:
            rec[t] = world.F(th if avg is None else thbar) - world.Fstar
        if t == T:
            break
        lr = lr0 / (1.0 + t / decay)
        state["world_ref"] = world
        al = alloc(t, state) if callable(alloc) else alloc       # callable allocation = gate
        U = rng.random((S, K))
        a = np.tile(s, (S, 1)).astype(int)
        mask = np.ones((S, K, d), bool)
        if isinstance(al, np.ndarray):                             # per-world (S,) bool: True = cover
            acov = np.floor(rho * s[weak] + U[:, weak]).astype(int)
            a[:, weak] = np.where(al[:, None], acov, a[:, weak])
            mask[:, weak, :] = np.where(al[:, None, None], True, ~lowmask[None, None, :])
        elif al == "cover":
            a[:, weak] = np.floor(rho * s[weak] + U[:, weak]).astype(int)
        elif al == "top":
            mask[:, weak, :] = ~lowmask[None, :]
        else:
            raise ValueError(al)
        pres = rng.random((S, K)) < p
        crash = rng.random((S, K)) < q
        f = rng.random((S, K))
        a = np.where(crash, np.floor(f * a).astype(int), a)
        a = np.where(pres, a, 0)
        rep = a > 0
        x = np.repeat(th[:, None, :], K, 1)
        amax = int(a.max()) if a.size else 0
        z = None
        cv = corr(state, world) if corr is not None else 0.0
        graw = np.zeros((S, K, d))
        for j in range(amax):
            act = (j < a)[:, :, None] & mask
            gr = world.h * (x - world.th) + sd * rng.standard_normal((S, K, d))
            if j == 0:
                z = gr.copy()
            graw = graw + np.where(act, gr, 0.0)
            x = np.where(act, x - lr * (gr + cv), x)
        ar = np.maximum(a, 1)[:, :, None]
        y = (th[:, None, :] - x) / (lr * ar)
        R = rep[:, :, None] & mask
        ctx = dict(graw=graw, y=y, R=R, a=a, z=z if z is not None else np.zeros((S, K, d)), th=th, lr=lr, t=t,
                   tau=tau_eff, c=c, state=state, world=world, alloc=al, kw=rule_kw or {})
        g, has = rule(ctx)
        m = np.where(has, beta * m - lr * g, m)
        th = np.where(has, th + eta_s * m, th)
        bad = ~np.isfinite(th).all(1) | (np.abs(th).max(1) > 1e6)
        th[bad] = 1e6
        if avg is not None:
            thbar = (1 - avg) * thbar + avg * th
    vals = np.mean([rec[t] for t in evals], 0)
    return dict(metric=float(np.mean(vals)), se=float(np.std(vals) / np.sqrt(S)), vals=vals, state=state)


# ----------------------------------------------------------------------------------------------- Bayesian DFC family
def _blockpool(x, blk):
    """mean of x (..., d) over the coordinates of each block, broadcast back to (..., d)."""
    out = np.empty_like(x)
    for b in np.unique(blk):
        idx = blk == b
        out[..., idx] = x[..., idx].mean(-1, keepdims=True)
    return out


def pooled_tau2(dh, V, n, D):
    """Unbiased pooled moment estimate of tau2 over SEEN clients (n > 0), per world: dh, V, n are (S, K, Dc) for the
    Dc coordinates of one block.  tau2_hat = SS / (Dc (K_seen - 1)) - mean V (equal-V approximation)."""
    seen = n > 0
    ks = seen[:, :, 0].sum(1).astype(float)
    w = seen.astype(float)
    dbar = (w * dh).sum(1, keepdims=True) / np.maximum(w.sum(1, keepdims=True), 1)
    SS = (w * (dh - dbar) ** 2).sum((1, 2))
    vbar = (w * np.minimum(V, 1e3)).sum((1, 2)) / np.maximum(w.sum((1, 2)), 1)
    return np.where(ks >= 2, SS / (D * np.maximum(ks - 1, 1)) - vbar, 0.0)


BGRID = np.linspace(0.0025, 0.9975, 200)          # grid on the shrinkage B = V/(V+tau2), slab = uniform on (0,1)


def bma_lambda(spread_b, vbar_b, nseen, Dcoords, V, w0=0.5, slab=True):
    """Posterior mean of lambda_k = tau2/(tau2+V_k) under the hyperprior  w0 * delta_{tau2=0} + (1-w0) * [B uniform],
    B = vbar/(vbar+tau2) (Morris' uniform-shrinkage prior).  Likelihood (equal-variance approximation):
    SS ~ (tau2 + vbar) chi2_nu, SS = nseen*spread*Dcoords, nu = Dcoords*(nseen-1).  In B: L(B) ∝ B^{nu/2} e^{-B SS/(2 vbar)}.
    Shapes: spread_b, vbar_b, nseen (S,1,d) pooled per block (same value on a block's coordinates); V (S,K,d).
    Returns lam (S,K,d) and the posterior probability of the spike pspike (S,1,d)."""
    nu = np.maximum(Dcoords * (nseen - 1), 0)[..., None]                 # (S,1,d,1)
    u = (nseen * spread_b * Dcoords / (2 * np.maximum(vbar_b, 1e-300)))[..., None]
    B = BGRID[None, None, None, :]
    logL = 0.5 * nu * np.log(B) - u * B                                  # (S,1,d,G)
    logL1 = -u[..., 0]                                                   # spike: B = 1
    mx = np.maximum(logL.max(-1), logL1)
    wB = np.exp(logL - mx[..., None])
    slabmass = wB.mean(-1)                                               # ∫_0^1 (uniform prior), Riemann
    spike = np.exp(logL1 - mx)
    if not slab:
        w0 = 0.0
    pspike = w0 * spike / (w0 * spike + (1 - w0) * slabmass)
    tau2 = vbar_b[..., None] * (1 - B) / B                               # (S,1,d,G)
    lamg = tau2[:, :, :, :] / (tau2 + V[..., None])                      # (S,K,d,G)
    lam_slab = (wB[:, :, :, :] * lamg).mean(-1) / slabmass
    lam = (1 - pspike) * lam_slab
    return lam, pspike


def make_bdfc(gmin=0.05, tau_mode="dl", pool=False, weights="pi", w0=0.5, memory="run", q_over_s2=None,
              wgate=None, Rh=10.0):
    """EB-DFC with a choice of hyperparameter treatment.
    tau_mode: 'dl'     = qsim.make_ebdfc's plug-in  max(0, spread - vbar)   (pool=False reproduces make_ebdfc 'pi')
              'oracle' = the true tau2 of the world (t2, hhet = 0)         (not implementable; a ceiling)
              'bma'    = posterior mean of lambda under spike(w0)+uniform-shrinkage slab hyperprior (Bayes rule)
              'hb'     = same with no spike (w0 = 0)
              'zero'   = lambda = 0 (must equal COVER)
    pool: pool spread/vbar over the coordinates of a block (hierarchical prior: one tau_b^2 per block).
    memory: 'run' = qsim gain max(1/n, gmin), V recursion of a constant; 'kalman' = local-level Kalman with drift
            variance q = q_over_s2 * s2 (gain and V from the Riccati recursion)."""
    def corr(state, world):
        if "dh" not in state:
            return 0.0
        dhl = state["lam"] * state["dh"]
        return -(dhl - np.einsum("k,skd->sd", world.c["pi"], dhl)[:, None, :])

    def rule(ctx):
        st, R, z, pi, a, world = ctx["state"], ctx["R"], ctx["z"], ctx["c"]["pi"], ctx["a"], ctx["world"]
        S, K, d = R.shape
        s2 = world.s2[None, None, :]
        if "dh" not in st:
            st["dh"] = np.zeros((S, K, d)); st["n"] = np.zeros((S, K, d)); st["V"] = np.full((S, K, d), 1e6)
            st["lam"] = np.zeros((S, K, d)); st["tau2"] = np.zeros((S, 1, d)); st["pspike"] = np.ones((S, 1, d))
        dh = st["dh"]
        use_re = weights != "pi"
        if wgate is not None:                            # weight gate (rule G2): (t0, tau2c)
            t0, t2c = wgate
            if ctx["t"] >= t0 and "wg" not in st:
                low = world.blk == 1
                st["wg_tau2"] = pooled_tau2(st["dh"][:, :, low], st["V"][:, :, low], st["n"][:, :, low], world.D)
                st["wg"] = st["wg_tau2"] < t2c                       # True = IID-like -> random-effects weights
            use_re = st["wg"][:, None] if "wg" in st else False
        if weights == "baw":                             # bias-aware precision weights (Prop W), horizon Rh
            pr = pi[None, :, None] * R
            prn = pr / np.maximum(pr.sum(1, keepdims=True), 1e-12)          # pi renormalised over reporters
            res = (1 - st["lam"]) ** 2 * st["tau2"] + st["lam"] ** 2 * np.minimum(st["V"], 1e3)
            rho2 = (prn * res).sum(1, keepdims=True)                         # residual offset variance (pi-avg)
            qk = s2 / (np.maximum(a, 1)[:, :, None] * Rh)
            den = np.where(R, 1.0 / (rho2 + qk), 0.0)
            half_nu = (1 - (prn * rho2 * den).sum(1, keepdims=True)) / np.maximum(den.sum(1, keepdims=True), 1e-300)
            w = np.where(R, (prn * rho2 + half_nu) * den, 0.0)
            tot = w.sum(1); has = R.any(1)
            g = ctx["tau"] * (w * np.where(R, ctx["y"], 0)).sum(1) / np.where(has, tot, 1)
        elif wgate is None and not use_re:
            g, has = rule_cover(ctx)
        else:                                            # random-effects precision weights (08 'dl' variant)
            lam, tau2 = st["lam"], st["tau2"]
            Vc = np.minimum(st["V"], 1e3)
            res = (1 - lam) ** 2 * tau2 + lam ** 2 * Vc
            prec = 1.0 / (res + s2 / np.maximum(a, 1)[:, :, None])
            w = pi[None, :, None] * R * prec
            tot = w.sum(1); has = tot > 0
            g = ctx["tau"] * (w * np.where(R, ctx["y"], 0)).sum(1) / np.where(has, tot, 1)
            if wgate is not None:
                gp, hp = rule_cover(ctx)
                g = np.where(use_re, g, gp); has = np.where(use_re, has, hp)
        wr = pi[None, :, None] * R
        tot = wr.sum(1, keepdims=True)
        chat = (wr * np.where(R, z - dh, 0)).sum(1, keepdims=True) / np.where(tot > 0, tot, 1)
        e = z - chat
        n = st["n"] + R
        if memory == "run":
            gain = np.where(R, np.maximum(1.0 / np.maximum(n, 1), gmin), 0.0)
            st["V"] = np.where(R, np.where(n == 1, s2, (1 - gain) ** 2 * st["V"] + gain ** 2 * s2), st["V"])
        else:                                            # Kalman, flat initial prior (first obs: gain 1, V = s2)
            qd = q_over_s2 * s2
            Pm = np.where(n == 1, np.inf, st["V"] + qd)
            gain = np.where(R, np.where(n == 1, 1.0, Pm / (Pm + s2)), 0.0)
            Vnew = np.where(n == 1, s2, (1 - gain) * Pm)
            st["V"] = np.where(R, Vnew, st["V"] + np.where(n > 0, qd, 0.0))   # drift inflates unseen-round V
        st["dh"] = dh + gain * (e - dh)
        st["n"] = n
        seen = n > 0
        ws = pi[None, :, None] * seen
        wt = np.maximum(ws.sum(1, keepdims=True), 1e-12)
        dbar = (ws * st["dh"]).sum(1, keepdims=True) / wt
        spread = (ws * (st["dh"] - dbar) ** 2).sum(1, keepdims=True) / wt
        vbar = (ws * np.minimum(st["V"], 1e3)).sum(1, keepdims=True) / wt
        nseen = seen.sum(1, keepdims=True).astype(float)
        if pool:
            spread_p, vbar_p, nseen_p = (_blockpool(spread, world.blk), _blockpool(vbar, world.blk),
                                         _blockpool(nseen, world.blk))
            Dc = world.D
        else:
            spread_p, vbar_p, nseen_p, Dc = spread, vbar, nseen, 1
        if tau_mode == "dl":
            tau2 = np.maximum(spread_p - vbar_p, 0.0)
            lam = np.where(seen, tau2 / (tau2 + st["V"]), 0.0)
        elif tau_mode == "oracle":
            tau2 = np.broadcast_to(world.t2[None, None, :], (S, 1, d))
            lam = np.where(seen, tau2 / (tau2 + st["V"]), 0.0)
        elif tau_mode in ("bma", "hb"):
            # pooled stats and V are identical on a block's coordinates here (shared R, same s2): compute on one
            # representative coordinate per block and broadcast (exact, only saves time)
            ri = np.array([np.flatnonzero(world.blk == b)[0] for b in np.unique(world.blk)]) if pool else np.arange(d)
            back = world.blk if pool else np.arange(d)
            lam, ps = bma_lambda(spread_p[..., ri], vbar_p[..., ri], nseen_p[..., ri], Dc,
                                 np.minimum(st["V"][..., ri], 1e3), w0=w0 if tau_mode == "bma" else 0.0, slab=True)
            lam, ps = lam[..., back], ps[..., back]
            lam = np.where(seen & (nseen_p >= 2), lam, 0.0)
            st["pspike"] = ps
            tau2 = np.maximum(spread_p - vbar_p, 0.0)
        elif tau_mode == "zero":
            tau2 = np.zeros((S, 1, d)); lam = np.zeros((S, K, d))
        else:
            raise ValueError(tau_mode)
        st["tau2"] = tau2
        st["lam"] = lam
        return g, has
    return rule, corr


GRID = [(es, be) for be in (0.0, 0.5, 0.8, 0.9)
        for es in (0.007, 0.01, 0.014, 0.02, 0.035, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.5, 0.75)]


def tune(make_world, rule, grid=GRID, seed=6001, **kw):
    res = {}
    for es, be in grid:
        res[(es, be)] = run(make_world(), rule, eta_s=es, beta=be, seed=seed, **kw)
    k = min(res, key=lambda k: res[k]["metric"])
    es_vals = sorted({g[0] for g in grid})
    edge = k[0] in (es_vals[0], es_vals[-1]) or k[1] == max(g[1] for g in grid)
    return k, res[k], edge


def selftest():
    """D = 1 must reproduce qsim exactly (COVER and EB-DFC 'pi')."""
    w1 = qsim.World("X", 200, 6000); w2 = World2("X", 200, 6000)
    r1 = qsim.run(w1, qsim.rule_cover, eta_s=0.2, beta=0.5, seed=6001)
    r2 = run(w2, rule_cover, eta_s=0.2, beta=0.5, seed=6001)
    ru, cu = qsim.make_ebdfc(0.05, "pi"); rb, cb = make_bdfc(0.05, "dl")
    r3 = qsim.run(qsim.World("X", 200, 6000), ru, eta_s=0.2, beta=0.5, seed=6001, corr=cu)
    r4 = run(World2("X", 200, 6000), rb, eta_s=0.2, beta=0.5, seed=6001, corr=cb)
    rz, cz = make_bdfc(0.05, "zero")
    r5 = run(World2("X", 200, 6000), rz, eta_s=0.2, beta=0.5, seed=6001, corr=cz)
    rt1 = qsim.run(qsim.World("H", 200, 6000), qsim.rule_cover, alloc="top", eta_s=0.2, beta=0.5, seed=6001)
    rt2 = run(World2("H", 200, 6000), rule_cover, alloc="top", eta_s=0.2, beta=0.5, seed=6001)
    print("COVER   qsim %.10f  bsim %.10f" % (r1["metric"], r2["metric"]))
    print("EBDFC   qsim %.10f  bsim %.10f" % (r3["metric"], r4["metric"]))
    print("lam=0   bsim %.10f  (must equal COVER)" % r5["metric"])
    print("top     qsim %.10f  bsim %.10f" % (rt1["metric"], rt2["metric"]))
    assert abs(r1["metric"] - r2["metric"]) < 1e-12 and abs(r3["metric"] - r4["metric"]) < 1e-12
    assert abs(r5["metric"] - r1["metric"]) < 1e-12 and abs(rt1["metric"] - rt2["metric"]) < 1e-12
    print("selftest OK")


if __name__ == "__main__":
    selftest()


# ----------------------------------------------------------------------------------------- posterior-loss gate
def make_gate(t0, tau2c, weak=GPT2["weak"]):
    """Allocation gate (Part B, rule G).  Rounds t < t0: top-only allocation (weak clients never send lower blocks).
    At t = t0, per world, estimate the lower-block heterogeneity from the STRONG clients' drift-free offset memory,
    pooled over the D lower coordinates (unbiased moment estimate, equal-V approximation):
        tau2_hat = SS / (D (Ks - 1)) - Vbar ,
    and switch to the COVER allocation iff tau2_hat > tau2c (posterior-median Bayes rule for a single crossing of the
    two arms' loss curves; exchangeability: weak clients share the strong clients' tau2_low).  The decision is final.
    Must be used with a make_bdfc rule (it reads that rule's state)."""
    def alloc(t, state):
        if t < t0 or "dh" not in state:
            return "top"
        if "gate" not in state:
            w = state["world_ref"]
            low = w.blk == 1
            tau2 = pooled_tau2(state["dh"][:, ~weak][:, :, low], state["V"][:, ~weak][:, :, low],
                               state["n"][:, ~weak][:, :, low], w.D)
            state["gate"] = tau2 > tau2c
            state["gate_tau2"] = tau2
        return state["gate"]
    return alloc


def make_bdfc_w(kappa=1.0):
    """BMA-pool DFC whose update uses fixed sample weights pi_k a_k^kappa (qsim.rule_cover_w) instead of pi."""
    rule0, corr = make_bdfc(0.05, "bma", pool=True)
    def rule(ctx):
        rule0(ctx)                                   # updates the offset memory / lambda (its direction is discarded)
        return qsim.rule_cover_w(ctx, kappa)
    return rule, corr
