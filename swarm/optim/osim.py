"""osim.py -- optimizer-session simulator (2026-11-21).  A copy of swarm/bayes/bsim.run (itself code-identical to
swarm/conductor2/qsim.run at D=1) with additions; the original files are not modified.

Additions:
  * Polyak-averaged deployment (PA): at every evaluation t the server also deploys
        thbar_t = sum_{s=t0}^{t} eta_s theta_s / sum_{s=t0}^{t} eta_s     (eta_s = local lr of round s)
    for several burn-ins t0 at once (same run, same randomness), plus the plain iterate.  -> run(...)["pa"][t0]
  * oracle Bayes estimator from ALL gradient queries (sufficient statistics x - g/h per client): the exact posterior
    mean of theta* under the true Gaussian world prior.  Its risk is the sample floor of Theorem O4 (c unknown,
    proper prior).  -> run(..., bayes=True)["bayes"]
  * per-client local lr multipliers lrk (K,) (reports are normalised by each client's own lr, as FedNova does).
Rules: make_ebdfc_p (EB-DFC with the exact unbiased pooled tau2 of the coordinator's note, 2026-11-21) with weights
'pi' | 'baw' (Prop W, fixed R) | 'wdyn' (Prop W with participation-corrected, dynamics-derived horizon).
"""
import sys, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bayes"))
sys.path.insert(0, os.path.join(HERE, "..", "conductor2"))
import qsim  # noqa: E402
import bsim  # noqa: E402
from qsim import GPT2, WORLDS, rule_cover  # noqa: E402,F401
from bsim import World2  # noqa: E402,F401

PA_T0 = (0, 3, 5, 8, 12, -2, -3, -4, -5)  # -2: t0 = ceil(t/2); -3/-4/-5: t0=0 with polynomial weights eta_s (s+1)^p, p=2/4/8


def run(world, rule, alloc="cover", lr0=0.2, decay=20.0, eta_s=1.0, beta=0.5, T=40, seed=0, evals=(25, 30, 35, 40),
        corr=None, rule_kw=None, pa_t0=PA_T0, bayes=False, lrk=None, defilter=None):
    c, S, K, d = world.c, world.S, world.K, world.d
    rng = np.random.default_rng([seed, 7])
    pi, p, q, s, weak, rho = c["pi"], c["p"], c["q"], c["s"], c["weak"], c["rho"]
    tau_eff = float(pi @ s)
    th = np.zeros((S, d)); m = np.zeros((S, d))
    state = {"eta_s": eta_s, "beta": beta, "lr0": lr0, "decay": decay}
    rec, recpa, recb = {}, {t0: {} for t0 in pa_t0}, {}
    hist, lrs = [], []                                          # theta_s and eta_s for PA
    sd = np.sqrt(world.s2)
    lowmask = world.blk == 1
    lrk = np.ones(K) if lrk is None else np.asarray(lrk, float)
    if bayes:
        sx = np.zeros((S, K, d)); nq = np.zeros((S, K, d))
    for t in range(T + 1):
        hist.append(th.copy()); lrs.append(lr0 / (1.0 + t / decay))
        if t in evals:
            rec[t] = world.F(th) - world.Fstar
            for t0 in pa_t0:
                pw = 0
                tt0 = int(np.ceil(t / 2)) if t0 == -2 else t0
                if t0 in (-3, -4, -5):
                    tt0, pw = 0, {-3: 2, -4: 4, -5: 8}[t0]
                if t0 == 0:
                    tt0 = t                                     # t0 = 0 slot is reused for "plain iterate"
                ws = np.array(lrs[tt0:t + 1]) * (np.arange(tt0, t + 1) + 1.0) ** pw
                H = np.array(hist[tt0:t + 1])
                tb = np.einsum("s,sid->id", ws, H) / ws.sum()
                recpa[t0][t] = world.F(tb) - world.Fstar
            if bayes:
                recb[t] = world.F(bayes_post(world, sx, nq)) - world.Fstar
        if t == T:
            break
        lr = lr0 / (1.0 + t / decay)
        state["world_ref"] = world
        state["t"] = t
        U = rng.random((S, K))
        a = np.tile(s, (S, 1)).astype(int)
        mask = np.ones((S, K, d), bool)
        if alloc == "cover":
            a[:, weak] = np.floor(rho * s[weak] + U[:, weak]).astype(int)
        elif alloc == "top":
            mask[:, weak, :] = ~lowmask[None, :]
        else:
            raise ValueError(alloc)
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
        lrkk = (lr * lrk)[None, :, None]
        for j in range(amax):
            act = (j < a)[:, :, None] & mask
            gr = world.h * (x - world.th) + sd * rng.standard_normal((S, K, d))
            if j == 0:
                z = gr.copy()
            if bayes:
                sx += np.where(act, x - gr / world.h, 0.0); nq += act
            graw = graw + np.where(act, gr, 0.0)
            x = np.where(act, x - lrkk * (gr + cv), x)
        ar = np.maximum(a, 1)[:, :, None]
        y = (th[:, None, :] - x) / (lrkk * ar)
        if defilter is not None:                                # oracle de-filtering y_k / phi_{a_k}(eta_k h)
            xx = lrkk * world.h
            phi = (1 - (1 - xx) ** ar) / (ar * xx)
            y = y / phi
        R = rep[:, :, None] & mask
        ctx = dict(graw=graw, y=y, R=R, a=a, z=z if z is not None else np.zeros((S, K, d)), th=th, lr=lr, t=t,
                   tau=tau_eff, c=c, state=state, world=world, alloc=alloc, kw=rule_kw or {})
        g, has = rule(ctx)
        m = np.where(has, beta * m - lr * g, m)
        th = np.where(has, th + eta_s * m, th)
        bad = ~np.isfinite(th).all(1) | (np.abs(th).max(1) > 1e6)
        th[bad] = 1e6
    out = {}
    vals = np.mean([rec[t] for t in evals], 0)
    out["metric"] = float(np.mean(vals)); out["se"] = float(np.std(vals) / np.sqrt(S))
    out["pa"] = {}
    for t0 in pa_t0:
        v = np.mean([recpa[t0][t] for t in evals], 0)
        out["pa"][t0] = (float(np.mean(v)), float(np.std(v) / np.sqrt(S)))
    if bayes:
        v = np.mean([recb[t] for t in evals], 0)
        out["bayes"] = (float(np.mean(v)), float(np.std(v) / np.sqrt(S)))
        out["nq"] = nq.mean(0)
    out["state"] = state
    return out


def bayes_post(world, sx, nq):
    """Exact posterior mean of theta* = c + sum_k pi_k o_k (common h, hhet=0) given per-client sums of the transformed
    observations x - g/h = theta_k - xi/h.  Prior: c ~ N(0, mu2/h^2), o_k ~ N(0, t2/h^2) iid; obs var s2/h^2."""
    W = WORLDS[world.name]
    D = world.D
    h = world.h[0, 0, 0]
    A = np.repeat(np.asarray(W["t2"], float), D) / h ** 2           # (d,)
    C0 = np.repeat(np.asarray(W["mu2"], float), D) / h ** 2
    B1 = world.s2 / h ** 2
    pi = world.c["pi"]
    n = nq
    ybar = np.where(n > 0, sx / np.maximum(n, 1), 0.0)
    # theta_k | c ~ N(c, A); ybar_k | theta_k ~ N(theta_k, B1/n).  Marginal ybar_k | c ~ N(c, A + B1/n) (n>0).
    Bk = np.where(n > 0, B1 / np.maximum(n, 1), np.inf)
    prec = np.where(n > 0, 1.0 / (A + Bk), 0.0)                     # (S,K,d)
    cpost_prec = 1.0 / C0 + prec.sum(1)                              # (S,d)
    chat = (prec * ybar).sum(1) / cpost_prec
    lam = np.where(n > 0, A / (A + Bk), 0.0)
    thk = chat[:, None, :] + lam * (ybar - chat[:, None, :])
    return np.einsum("k,skd->sd", pi, thk)


# ------------------------------------------------------------------------------------------------ rules
def pooled_tau2_exact(dh, V, seen, pi, blk):
    """Coordinator's exact unbiased estimator (2026-11-21), pooled over each block's coordinates, over SEEN clients
    with pi renormalised over them:  tau2 = max(0, [Q - sum pk(1-pk) V_k] / (1 - sum pk^2)),
    Q = sum_k pk (dh_k - dbar)^2.  dh, V: (S,K,d); seen: (S,K,d) bool.  Returns (S,1,d)."""
    pk = pi[None, :, None] * seen
    pk = pk / np.maximum(pk.sum(1, keepdims=True), 1e-12)
    dbar = (pk * dh).sum(1, keepdims=True)
    Q = (pk * (dh - dbar) ** 2).sum(1, keepdims=True)
    Vt = (pk * (1 - pk) * np.minimum(V, 1e3)).sum(1, keepdims=True)
    den = 1 - (pk ** 2).sum(1, keepdims=True)
    num = bsim._blockpool(Q - Vt, blk)
    den = bsim._blockpool(den, blk)
    return np.where(den > 1e-9, np.maximum(num / np.maximum(den, 1e-9), 0.0), 0.0)


def _mmae_update(st, R, z, pi, wr, tot, s2, world, QM, meps):
    """Multiple-model offset memory (02_math/09 §8b): one Kalman memory per drift model q_m = QM[m]*s2, model
    weights mu per (seed, block) from the Gaussian innovation likelihood with an IMM-style floor meps, output
    moment-matched.  Lone reporters are skipped.  Mutates st (dh, V = combined predicted variance, lam, tau2)."""
    M = len(QM)
    S, K, d = R.shape
    if "dhm" not in st:
        st["dhm"] = np.zeros((M, S, K, d)); st["Vm"] = np.full((M, S, K, d), 1e6)
        st["logmu"] = np.full((M, S, 1, d), -np.log(M))
    Ru = R & (R.sum(1, keepdims=True) >= 2)
    first = Ru & (st["n"] == 0)
    pn = wr / np.where(tot > 0, tot, 1)
    Robs = s2 * (1 - 2 * pn + (pn ** 2).sum(1, keepdims=True))
    ll = np.zeros((M, S, 1, d))
    for m in range(M):
        dhm, Vm = st["dhm"][m], st["Vm"][m]
        chat = (wr * np.where(R, z - dhm, 0)).sum(1, keepdims=True) / np.where(tot > 0, tot, 1)
        e = z - chat
        upd = Ru & ~first
        Sp = Vm + Robs
        nu = e - dhm
        llc = np.where(upd, -0.5 * (np.log(np.maximum(Sp, 1e-300)) + nu ** 2 / np.maximum(Sp, 1e-300)), 0.0)
        ll[m] = bsim._blockpool(llc.sum(1, keepdims=True), world.blk) * (world.blk.size / len(np.unique(world.blk)))
        gain = np.where(upd, Vm / np.maximum(Sp, 1e-300), 0.0)
        st["dhm"][m] = np.where(first, e, dhm + gain * nu)
        st["Vm"][m] = np.where(first, Robs, np.where(upd, (1 - gain) * Vm, Vm))
    st["n"] = st["n"] + Ru
    lg = st["logmu"] + ll
    mu = np.exp(lg - lg.max(0, keepdims=True)); mu = mu / mu.sum(0, keepdims=True)
    mu = (1 - meps) * mu + meps / M
    st["logmu"] = np.log(mu)
    seen = st["n"] > 0
    dh = (mu * st["dhm"]).sum(0)
    spr = (st["dhm"] - dh[None]) ** 2                               # per coordinate (blocks share mu)
    Vpre = (mu * (st["Vm"] + spr)).sum(0)
    tau2 = pooled_tau2_exact(dh, np.where(seen, Vpre, 1e6), seen, pi, world.blk)
    for m in range(M):
        st["Vm"][m] = np.where(seen, st["Vm"][m] + QM[m] * s2, 1e6)
    P = (mu * (st["Vm"] + spr)).sum(0)
    st["dh"] = dh
    st["tau2"] = tau2
    st["V"] = np.where(seen, P, 1e6)
    st["lam"] = np.where(seen, tau2 / (tau2 + st["V"]), 0.0)
    st["mu_last"] = mu[:, :, 0, :]
    return None


def make_ebdfc_p(gmin=0.05, weights="pi", Rh=10.0, pcorr=False, rmode="fixed", pa_t0=5, mper=False, kq=None,
                 mm=None, meps=0.05):
    """EB-DFC with the exact pooled tau2.  weights:
       'pi'   : COVER weights (baseline 'EB-DFC pooled').
       'baw'  : Prop W (bayes REPORT) with fixed horizon Rh: w_k = (p_k rho2 + nu/2)/(rho2 + s2/(a_k R)).
       'wdyn' : Prop W with R from the server dynamics (Prop O6):
                rmode='hb'  : R = R_HB(G_t) = (1-b)(2(1+b)-G)/(G(1+b)), G_t = eta_s lr tau h M_t (oracle h: diagnostic)
                rmode='pa'  : R = W_eff(t) of the PA window (curvature-free), R = 1 + ... before t0
                pcorr       : multiply each client's R by its empirical report frequency P_k
                mper        : per-client residual variance m_k instead of the pi-average rho2.
       kq: None = running memory with gain floor gmin (08).  A number = drift-aware Kalman memory of
           02_math/09 (as code/kill/dfc_smallnet.py '-k<r>'): drift q = kq*s2 per round, observation noise
           R = s2(1 - 2p_k + sum p^2); st['V'] holds the PREDICTED variance P; tau2 uses the pre-prediction V,
           lambda uses P = V + q (every seen client, every round: absent clients age)."""
    def corr(state, world):
        if "dh" not in state:
            return 0.0
        dhl = state["lam"] * state["dh"]
        return -(dhl - np.einsum("k,skd->sd", world.c["pi"], dhl)[:, None, :])

    def rule(ctx):
        st, R, z, pi, a, world, t = ctx["state"], ctx["R"], ctx["z"], ctx["c"]["pi"], ctx["a"], ctx["world"], ctx["t"]
        S, K, d = R.shape
        s2 = world.s2[None, None, :]
        if "dh" not in st:
            st["dh"] = np.zeros((S, K, d)); st["n"] = np.zeros((S, K, d)); st["V"] = np.full((S, K, d), 1e6)
            st["lam"] = np.zeros((S, K, d)); st["tau2"] = np.zeros((S, 1, d))
        dh = st["dh"]
        if weights == "pi":
            g, has = rule_cover(ctx)
        else:
            pr = pi[None, :, None] * R
            prn = pr / np.maximum(pr.sum(1, keepdims=True), 1e-12)
            res = (1 - st["lam"]) ** 2 * st["tau2"] + st["lam"] ** 2 * np.minimum(st["V"], 1e3)
            rho2 = res if mper else (prn * res).sum(1, keepdims=True)
            if weights == "baw":
                Rk = Rh
            else:
                if rmode == "hb":
                    lr = ctx["lr"]; h = world.h[:, :, :].mean()
                    xx = lr * h; ar = np.maximum(a, 1)[:, :, None]
                    phi = (1 - (1 - xx) ** ar) / (ar * xx)
                    M = (prn * phi).sum(1, keepdims=True)
                    G = st["eta_s"] * lr * ctx["tau"] * h * M
                    b = st["beta"]
                    Rk = np.maximum((1 - b) * (2 * (1 + b) - G) / (np.maximum(G, 1e-9) * (1 + b)), 1.0)
                else:
                    lrs = st["lr0"] / (1.0 + np.arange(t + 1) / st["decay"])
                    if t >= pa_t0:
                        wwin = lrs[pa_t0:t + 1]
                        Rk = max(1.0, wwin.sum() ** 2 / (wwin ** 2).sum())
                    else:
                        Rk = 1.0
                if pcorr:
                    Pk = (st["n"] + R) / (t + 1.0)
                    Rk = np.maximum(Rk * Pk, 1e-3)
            qk = s2 / (np.maximum(a, 1)[:, :, None] * Rk)
            den = np.where(R, 1.0 / (rho2 + qk), 0.0)
            half_nu = (1 - (prn * rho2 * den).sum(1, keepdims=True)) / np.maximum(den.sum(1, keepdims=True), 1e-300)
            w = np.where(R, (prn * rho2 + half_nu) * den, 0.0)
            tot = w.sum(1); has = R.any(1)
            g = ctx["tau"] * (w * np.where(R, ctx["y"], 0)).sum(1) / np.where(has, tot, 1)
            st["w_last"] = w
        wr = pi[None, :, None] * R
        tot = wr.sum(1, keepdims=True)
        if mm is not None:                                             # multiple-model memory (09 §8b)
            _mmae_update(st, R, z, pi, wr, tot, s2, world, (0.0, mm), meps)
            return g, has
        chat = (wr * np.where(R, z - dh, 0)).sum(1, keepdims=True) / np.where(tot > 0, tot, 1)
        e = z - chat
        n = st["n"] + R
        if kq is None:
            gain = np.where(R, np.maximum(1.0 / np.maximum(n, 1), gmin), 0.0)
            st["V"] = np.where(R, np.where(n == 1, s2, (1 - gain) ** 2 * st["V"] + gain ** 2 * s2), st["V"])
            st["dh"] = dh + gain * (e - dh)
            st["n"] = n
            seen = n > 0
            tau2 = pooled_tau2_exact(st["dh"], st["V"], seen, pi, world.blk)
            st["tau2"] = tau2
            st["lam"] = np.where(seen, tau2 / (tau2 + st["V"]), 0.0)
            return g, has
        # a lone reporter's e_k equals dh_k exactly (no information on offset differences): no update (09 §1)
        Ru = R & (R.sum(1, keepdims=True) >= 2)
        n = st["n"] + Ru
        pn = wr / np.where(tot > 0, tot, 1)                            # p_k over this round's reporters
        Robs = s2 * (1 - 2 * pn + (pn ** 2).sum(1, keepdims=True))
        P = st["V"]                                                    # predicted variance (1e6 = never seen)
        gain = np.where(Ru, np.where(n == 1, 1.0, P / np.maximum(P + Robs, 1e-300)), 0.0)
        Vpost = np.where(Ru, np.where(n == 1, Robs, (1 - gain) * P), P)
        st["dh"] = dh + gain * (e - dh)
        st["n"] = n
        seen = n > 0
        tau2 = pooled_tau2_exact(st["dh"], np.where(seen, Vpost, 1e6), seen, pi, world.blk)
        st["tau2"] = tau2
        st["V"] = np.where(seen, Vpost + kq * s2, 1e6)
        st["lam"] = np.where(seen, tau2 / (tau2 + st["V"]), 0.0)
        return g, has
    return rule, corr


GRID = [(es, be) for be in (0.0, 0.5, 0.8, 0.9)
        for es in (0.007, 0.01, 0.014, 0.02, 0.035, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5)]


def arm_factory(name):
    """name -> (rule, kw).  Arms: COVER, EBDFC-P, BAW10 (bayes incumbent, BMA-pool), BAW10-P, WHB, WHBP, WPA, WPAP."""
    if name == "COVER":
        return rule_cover, {}
    if name == "EBDFC-P":
        r, c = make_ebdfc_p(weights="pi"); return r, dict(corr=c)
    if name.startswith("BAWB"):                      # bayes' own BAW (BMA-pool), horizon R
        r, c = bsim.make_bdfc(0.05, "bma", pool=True, weights="baw", Rh=float(name[4:])); return r, dict(corr=c)
    if name.startswith("BAWP"):                      # Prop W fixed R on the exact pooled estimator
        r, c = make_ebdfc_p(weights="baw", Rh=float(name[4:])); return r, dict(corr=c)
    if name == "WHB":
        r, c = make_ebdfc_p(weights="wdyn", rmode="hb"); return r, dict(corr=c)
    if name == "WHBP":
        r, c = make_ebdfc_p(weights="wdyn", rmode="hb", pcorr=True); return r, dict(corr=c)
    if name == "WHBPM":
        r, c = make_ebdfc_p(weights="wdyn", rmode="hb", pcorr=True, mper=True); return r, dict(corr=c)
    if name.startswith("WPAP"):                      # WPAP<t0>
        r, c = make_ebdfc_p(weights="wdyn", rmode="pa", pcorr=True, pa_t0=int(name[4:])); return r, dict(corr=c)
    if name.startswith("WPA"):
        r, c = make_ebdfc_p(weights="wdyn", rmode="pa", pcorr=False, pa_t0=int(name[3:])); return r, dict(corr=c)
    if name.startswith("EBDFC-K"):                   # EB-DFC pi weights + drift-aware Kalman memory, q = r*s2 (09)
        r, c = make_ebdfc_p(weights="pi", kq=float(name[7:])); return r, dict(corr=c)
    if name.startswith("EBDFC-G"):                   # EB-DFC pi weights, gain floor g (08 memory)
        r, c = make_ebdfc_p(weights="pi", gmin=float(name[7:])); return r, dict(corr=c)
    if name.startswith("EBDFC-M"):                   # EB-DFC pi weights + multiple-model memory {0, r*s2} (09 §8b)
        r, c = make_ebdfc_p(weights="pi", mm=float(name[7:])); return r, dict(corr=c)
    if name.startswith("BAWK"):                      # Prop W (R = 10) + Kalman memory, q = r*s2
        r, c = make_ebdfc_p(weights="baw", Rh=10.0, kq=float(name[4:])); return r, dict(corr=c)
    if name == "COVER-UNF":                          # oracle de-filtered COVER (Prop O8)
        return rule_cover, dict(defilter=True)
    raise ValueError(name)


# ---- oracle DFC (exact corrections v_k = h_k-weighted offset of client k from theta*; common h): isolates the
# dynamics from memory error.  'ODFC' = pi weights, 'ODFC-W' = sample weights pi_k a_k (renormalised).
def oracle_corr(state, world):
    # corrected gradient h(x-th_k) - v_k must equal h(x - thstar):  v_k = h (thstar - th_k)
    return -(world.h * (world.thstar[:, None, :] - world.th))      # run() adds cv, i.e. uses gr + cv = gr - v_k


def _arm2(name):
    if name == "ODFC":
        return rule_cover, dict(corr=oracle_corr)
    if name == "ODFC-W":
        return (lambda ctx: qsim.rule_cover_w(ctx, 1.0)), dict(corr=oracle_corr)
    raise ValueError(name)


_af = arm_factory
def arm_factory(name):  # noqa: F811
    try:
        return _af(name)
    except ValueError:
        return _arm2(name)
