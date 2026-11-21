"""qsim.py — compact literal Monte-Carlo of exact M0 (local SGD on quadratics, local drift included) with the
GPT-2 participation / step constants of code/lm/fedlora.py.  Written 2026-11-21 for the method-improvement session.
Exploratory seeds >= 5000 (never confirmatory).

World ("RE" worlds of prover-3 / referee): 2 super-blocks, coordinate 0 = top (2 GPT-2 blocks), coordinate 1 = lower
(10 blocks).  Common Hessian h*I (or per-client h_k), client optima th_k = c + o_k with o_k ~ N(0, t2/h^2) per coord,
c ~ N(0, mu2/h^2), theta_0 = 0.  Per-step minibatch gradient noise ~ N(0, s2) per coordinate.
Measured t2/s2/mu2 (code/results/lm/tau_start.jsonl, normalised so lower-block noise = 1) are in WORLDS.

A round (code-exact): presence ~ Bern(p_k); steps a_k (strong: s_k; weak: COVER floor(rho s + u) full depth, or top-only
s_k on the top block); crash w.p. q_k: a <- floor(f a), skip if 0.  Local plain SGD from theta_t.  Report per trained
coordinate y_k = (theta_t - x_end)/(lr a_k) (path-average gradient).  Aggregator -> direction g (per coord) and a mask
of coords that had reporters; server heavy ball m <- beta m - lr*g ; theta <- theta + eta_s m on those coords.
COVER's g = tau_eff * sum_R (pi_k / sum_R pi) y_k.
Extra per-client info available to new rules: z_k = first-step minibatch gradient at theta_t (free to compute), a_k,
and the partial-path reports y_k^(j) for j <= a_k (free to compute; uplink cost if sent).
Metric: mean over t in {25,30,35,40} of E[F_pi(theta_t) - F_pi^*] (per-coordinate units, same as prover-3's T=40).
"""
import numpy as np

GPT2 = dict(K=5, pi=np.full(5, 0.2), p=np.array([1, .9, .8, .6, .5]), q=np.array([0, .05, .1, .3, .3]),
            s=np.array([40, 20, 10, 4, 2]), weak=np.array([0, 0, 0, 1, 1], bool), rho=0.7035458360522266)
# (top, low): t2 = between-client gradient variance, s2 = per-step minibatch noise variance, mu2 = start mean-gradient^2
WORLDS = {
    "X": dict(t2=np.array([0.0385, 0.9746]), s2=np.array([0.016, 1.0]), mu2=np.array([0.0289, 0.4873])),
    "H": dict(t2=np.array([0.0082, 0.2223]), s2=np.array([0.0177, 1.0]), mu2=np.array([0.0253, 0.4335])),
    "S1": dict(t2=np.array([0.0001, 0.0126]), s2=np.array([0.018, 1.0]), mu2=np.array([0.0245, 0.4262])),
}


class World:
    def __init__(self, name, S, seed, h=0.6, hhet=0.0, c=GPT2):
        if name.startswith("ADV"):                 # C.3 adversarial construction: h_k = lam_k I, th_k = 1/lam_k
            lam0 = {"ADV3": 3.0, "ADV03": 0.3}[name]
            K = c["K"]; self.name, self.S, self.K, self.c = name, S, K, c
            lam = np.array([lam0, 1, 1, 1, 1.0])
            self.h = np.broadcast_to(lam[None, :, None], (S, K, 2)).copy()
            self.th = np.broadcast_to((1 / lam)[None, :, None], (S, K, 2)).copy()
            self.s2 = np.array([0.09, 0.09])
            pi = c["pi"]; hp = np.einsum("k,skd->sd", pi, self.h)
            self.thstar = np.einsum("k,skd,skd->sd", pi, self.h, self.th) / hp
            self.Fstar = self.F(self.thstar)
            return
        W = WORLDS[name]
        rng = np.random.default_rng([seed, 1])
        K = c["K"]
        self.name, self.S, self.K, self.c = name, S, K, c
        # per-client curvature (diagonal, 2 coords): h_k = h * exp(hhet * N(0,1)) (common if hhet = 0)
        self.h = h * np.exp(hhet * rng.standard_normal((S, K, 2)))
        off = rng.standard_normal((S, K, 2)) * np.sqrt(W["t2"]) / h          # gradient offset at common curvature
        cc = rng.standard_normal((S, 1, 2)) * np.sqrt(W["mu2"]) / h
        self.th = cc + off                                                    # (S,K,2) client optima
        self.s2 = W["s2"]
        pi = c["pi"]
        hp = np.einsum("k,skd->sd", pi, self.h)
        self.thstar = np.einsum("k,skd,skd->sd", pi, self.h, self.th) / hp
        self.Fstar = self.F(self.thstar)

    def F(self, th):                       # th (S,2)
        e = th[:, None, :] - self.th
        return 0.5 * np.einsum("k,skd,skd->s", self.c["pi"], self.h, e * e)


def run(world, rule, alloc="cover", lr0=0.2, decay=20.0, eta_s=1.0, beta=0.5, T=40, seed=0, evals=(25, 30, 35, 40),
        noise_scale=1.0, full_part=False, rule_kw=None, nsteps=None, corr=None):
    """Literal MC.  rule(ctx) -> (g (S,2), has (S,2) bool).  Returns dict(metric, se, traj)."""
    c, S, K = world.c, world.S, world.K
    rng = np.random.default_rng([seed, 7])
    pi, p, q, s, weak, rho = c["pi"], c["p"], c["q"], c["s"], c["weak"], c["rho"]
    tau_eff = float(pi @ s)
    th = np.zeros((S, 2)); m = np.zeros((S, 2))
    state = {}
    rec = {}
    sd = np.sqrt(world.s2) * noise_scale
    for t in range(T + 1):
        if t in evals:
            rec[t] = world.F(th) - world.Fstar
        if t == T:
            break
        lr = lr0 / (1.0 + t / decay)
        # ---- allocation, presence, crash
        U = rng.random((S, K))
        a = np.tile(s, (S, 1)).astype(int)
        mask = np.ones((S, K, 2), bool)
        if alloc == "cover":
            a[:, weak] = np.floor(rho * s[weak] + U[:, weak]).astype(int)
        elif alloc == "top":
            mask[:, weak, 1] = False
        elif alloc == "full":                          # oracle: weak run s full-depth steps (not equal compute)
            pass
        else:
            raise ValueError(alloc)
        nmult = np.ones((S, K))                         # per-step noise-variance multiplier (batch size change)
        if nsteps is not None:                          # equal-step allocation: every client runs nsteps steps,
            acov = a.astype(float)                      # batch rescaled so samples = COVER's (equal compute)
            nmult = nsteps / np.maximum(acov, 1e-9)
            a = np.where(a > 0, nsteps, 0)
        pres = rng.random((S, K)) < (1.0 if full_part else p)
        crash = rng.random((S, K)) < (0.0 if full_part else q)
        f = rng.random((S, K))
        a = np.where(crash, np.floor(f * a).astype(int), a)
        a = np.where(pres, a, 0)
        rep = a > 0                                     # (S,K)
        # ---- local SGD (vectorised over S,K; per-step noise)
        x = np.repeat(th[:, None, :], K, 1)             # (S,K,2)
        amax = int(a.max()) if a.size else 0
        z = None
        partial = np.zeros((S, K, 2))                   # y^(j) at j = min(a, 3) kept for rules that want it
        cv = corr(state, world) if corr is not None else 0.0
        sdk = sd * np.sqrt(nmult)[:, :, None]
        graw = np.zeros((S, K, 2))
        for j in range(amax):
            act = (j < a)[:, :, None] & mask
            gr = world.h * (x - world.th) + sdk * rng.standard_normal((S, K, 2))
            if j == 0:
                z = gr.copy()
            graw = graw + np.where(act, gr, 0.0)
            x = np.where(act, x - lr * (gr + cv), x)
        ar = np.maximum(a, 1)[:, :, None]
        y = (th[:, None, :] - x) / (lr * ar)            # path-average gradient on trained coords
        R = rep[:, :, None] & mask                       # (S,K,2) reported
        ctx = dict(graw=graw, y=y, R=R, a=a, z=z if z is not None else np.zeros((S, K, 2)), th=th, lr=lr, t=t, tau=tau_eff,
                   c=c, state=state, world=world, alloc=alloc, kw=rule_kw or {})
        g, has = rule(ctx)
        m = np.where(has, beta * m - lr * g, m)
        th = np.where(has, th + eta_s * m, th)
        bad = ~np.isfinite(th).all(1) | (np.abs(th).max(1) > 1e6)
        th[bad] = 1e6
    vals = np.mean([rec[t] for t in evals], 0)
    return dict(metric=float(np.mean(vals)), se=float(np.std(vals) / np.sqrt(S)), vals=vals)


# ------------------------------------------------------------------ rules
def rule_cover(ctx):
    """COVER / FedNova-uniform as coded: tau_eff * reporter-renormalised pi-mean of path-average reports."""
    y, R, pi, tau = ctx["y"], ctx["R"], ctx["c"]["pi"], ctx["tau"]
    w = pi[None, :, None] * R
    tot = w.sum(1)
    has = tot > 0
    g = tau * (w * np.where(R, y, 0)).sum(1) / np.where(has, tot, 1)
    return g, has


def tune(world_fn, rule, alloc, grid, seed=0, **kw):
    out = {}
    for es, be in grid:
        r = run(world_fn(), rule, alloc=alloc, eta_s=es, beta=be, seed=seed, **kw)
        out[(es, be)] = r
    best = min(out, key=lambda k: out[k]["metric"])
    return best, out


GRID = [(es, be) for be in (0.0, 0.5, 0.8) for es in (0.02, 0.035, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.5, 0.75, 1.0)]


# SCAFFOLD (option II) adapted to per-block reporters and pi weights: local gradient g - c_k + c;
# c_k <- mean raw gradient along the path; c = sum_k pi_k c_k; server = FedNova-uniform of corrected reports.
def scaffold_corr(state, world):
    if "ck" not in state:
        return 0.0
    c = np.einsum("k,skd->sd", world.c["pi"], state["ck"])
    return c[:, None, :] - state["ck"]


def rule_scaffold(ctx):
    st, R, a = ctx["state"], ctx["R"], ctx["a"]
    S, K, _ = R.shape
    if "ck" not in st:
        st["ck"] = np.zeros((S, K, 2))
    g, has = rule_cover(ctx)
    newc = ctx["graw"] / np.maximum(a, 1)[:, :, None]
    st["ck"] = np.where(R, newc, st["ck"])
    return g, has


def make_scaffold_corr(lam=1.0, strong_only=False):
    """shrunk SCAFFOLD correction lam*(c - c_k); strong_only: weak clients run uncorrected."""
    def corr(state, world):
        if "ck" not in state:
            return 0.0
        c = np.einsum("k,skd->sd", world.c["pi"], state["ck"])
        v = lam * (c[:, None, :] - state["ck"])
        if strong_only:
            v = v * (~world.c["weak"])[None, :, None]
        return v
    return corr


# ---- drift-free control variates ("DFC"): offsets measured as first-step-gradient differences at the same theta_t
# (same filter for every client, so the common curvature term cancels exactly when H is common), smoothed by a
# per-(client, coord) memory with gain max(1/n, gmin); local runs use g_k(x) - lam * (dhat_k - sum_j pi_j dhat_j).
def make_dfc(lam=1.0, gmin=0.1):
    def corr(state, world):
        if "dh" not in state:
            return 0.0
        dh = state["dh"]
        dc = dh - np.einsum("k,skd->sd", world.c["pi"], dh)[:, None, :]
        return -lam * dc

    def rule(ctx):
        st, R, z, pi = ctx["state"], ctx["R"], ctx["z"], ctx["c"]["pi"]
        S, K, _ = R.shape
        if "dh" not in st:
            st["dh"] = np.zeros((S, K, 2)); st["n"] = np.zeros((S, K, 2))
        g, has = rule_cover(ctx)
        dh = st["dh"]
        w = pi[None, :, None] * R
        tot = w.sum(1, keepdims=True)
        # common-part estimate from this round's first-step gradients, offset-corrected
        chat = (w * np.where(R, z - dh, 0)).sum(1, keepdims=True) / np.where(tot > 0, tot, 1)
        e = z - chat
        n = st["n"] + R
        gain = np.where(R, np.maximum(1.0 / np.maximum(n, 1), gmin), 0.0)
        st["dh"] = dh + gain * (e - dh)
        st["n"] = n
        return g, has
    return rule, corr


def rule_cover_w(ctx, kappa=0.0):
    """FedNova-uniform with weights pi_k * a_k^kappa renormalised over reporters (kappa=0: COVER; 1: sample weights)."""
    y, R, pi, tau, a = ctx["y"], ctx["R"], ctx["c"]["pi"], ctx["tau"], ctx["a"]
    w = pi[None, :, None] * R * (np.maximum(a, 1).astype(float) ** kappa)[:, :, None]
    tot = w.sum(1)
    has = tot > 0
    g = tau * (w * np.where(R, y, 0)).sum(1) / np.where(has, tot, 1)
    return g, has


def make_dfc2(lam=1.0, gmin=0.1, kappa=1.0):
    """DFC with precision (steps^kappa) weights in the update."""
    _, corr = make_dfc(lam, gmin)
    def rule(ctx):
        st, R, z, pi = ctx["state"], ctx["R"], ctx["z"], ctx["c"]["pi"]
        S, K, _ = R.shape
        if "dh" not in st:
            st["dh"] = np.zeros((S, K, 2)); st["n"] = np.zeros((S, K, 2))
        g, has = rule_cover_w(ctx, kappa)
        dh = st["dh"]
        w = pi[None, :, None] * R
        tot = w.sum(1, keepdims=True)
        chat = (w * np.where(R, z - dh, 0)).sum(1, keepdims=True) / np.where(tot > 0, tot, 1)
        e = z - chat
        n = st["n"] + R
        gain = np.where(R, np.maximum(1.0 / np.maximum(n, 1), gmin), 0.0)
        st["dh"] = dh + gain * (e - dh)
        st["n"] = n
        return g, has
    return rule, corr


def make_ebdfc(gmin=0.05, weights="dl", lam_fixed=None, s2_known=True):
    """Empirical-Bayes DFC.  Offset memory dh_k (first-step-gradient differences, gain max(1/n, gmin)) with tracked
    estimation variance V_k (per coord, units of the per-step noise s2).  Between-client heterogeneity
    tau2_hat = max(0, sum_k pi_k (dh_k - dbar)^2 - sum_k pi_k V_k)  (method of moments, DerSimonian-Laird type).
    Shrinkage lam_k = tau2/(tau2 + V_k); local runs use g_k(x) - (lam_k dh_k - sum_j pi_j lam_j dh_j).
    weights: 'pi' = COVER weights; 'dl' = pi_k / (tau2_res + s2/a_k) renormalised (random-effects weights), with
    tau2_res = residual heterogeneity after correction (approx sum pi ((1-lam)^2 tau2 + lam^2 V))."""
    def corr(state, world):
        if "dh" not in state:
            return 0.0
        dhl = state["lam"] * state["dh"]
        return -(dhl - np.einsum("k,skd->sd", world.c["pi"], dhl)[:, None, :])

    def rule(ctx):
        st, R, z, pi, a = ctx["state"], ctx["R"], ctx["z"], ctx["c"]["pi"], ctx["a"]
        S, K, _ = R.shape
        s2 = ctx["world"].s2[None, None, :]
        if "dh" not in st:
            st["dh"] = np.zeros((S, K, 2)); st["n"] = np.zeros((S, K, 2)); st["V"] = np.full((S, K, 2), 1e6)
            st["lam"] = np.zeros((S, K, 2)); st["tau2"] = np.zeros((S, 1, 2))
        dh = st["dh"]
        # ---- update direction
        if weights == "pi":
            g, has = rule_cover(ctx)
        else:
            lam, tau2 = st["lam"], st["tau2"]
            Vc = np.minimum(st["V"], 1e3)
            res = ((1 - lam) ** 2 * tau2 + lam ** 2 * Vc) if weights == "dl" else tau2 + 0 * Vc
            prec = 1.0 / (res + s2 / np.maximum(a, 1)[:, :, None])
            w = pi[None, :, None] * R * prec
            tot = w.sum(1); has = tot > 0
            g = ctx["tau"] * (w * np.where(R, ctx["y"], 0)).sum(1) / np.where(has, tot, 1)
        # ---- offset memory update
        wr = pi[None, :, None] * R
        tot = wr.sum(1, keepdims=True)
        chat = (wr * np.where(R, z - dh, 0)).sum(1, keepdims=True) / np.where(tot > 0, tot, 1)
        e = z - chat
        n = st["n"] + R
        gain = np.where(R, np.maximum(1.0 / np.maximum(n, 1), gmin), 0.0)
        st["dh"] = dh + gain * (e - dh)
        st["V"] = np.where(R, np.where(n == 1, s2, (1 - gain) ** 2 * st["V"] + gain ** 2 * s2), st["V"])
        st["n"] = n
        # ---- heterogeneity estimate and shrinkage (only clients with >= 1 measurement)
        seen = n > 0
        ws = pi[None, :, None] * seen
        wt = np.maximum(ws.sum(1, keepdims=True), 1e-12)
        dbar = (ws * st["dh"]).sum(1, keepdims=True) / wt
        spread = (ws * (st["dh"] - dbar) ** 2).sum(1, keepdims=True) / wt
        vbar = (ws * np.minimum(st["V"], 1e3)).sum(1, keepdims=True) / wt
        tau2 = np.maximum(spread - vbar, 0.0)
        st["tau2"] = tau2
        st["lam"] = np.where(seen, tau2 / (tau2 + st["V"]), 0.0) if lam_fixed is None else np.where(seen, lam_fixed, 0.0)
        return g, has
    return rule, corr
