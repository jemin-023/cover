"""dqsim.py -- M0 with finite client samples (M0-DQ, 02_math/10 §1, 2026-11-23).

World: swarm/robust/rexp.World3 (itself bsim.World2), plus m_k = n_k / B (number of distinct minibatches in client k's
data). Client k trains on its EMPIRICAL quadratic, optimum th_hat_k = th_k + e_k, e_k ~ N(0, s2 / (m_k h^2)) drawn once
per world (gradient-unit sample-noise variance v_k = s2 / m_k, exact in the location model); the metric is the
POPULATION excess F_pi(theta) - F_pi* (th_k, unchanged). Minibatch noise stays fresh N(0, s2) per step (the
with-replacement approximation; the finite-population correlation between minibatch noise and e_k is ignored).
With m = inf the world equals World3 (up to e ~ 0).

Arms (osim.run conventions; every arm tuned over osim.GRID):
  COVER, EBDFC-K0.4                      as in swarm/optim (pi target)
  COVER-DQ                               aggregation weights w* (Thm DQ1) on the reporters; tau2_pop from the
                                         first-step z spread (EWMA .9, minus noise s2 + v), block-pooled
  EBDFC-K0.4-DQ                          w* in the aggregation AND the DC gauge mean; tau2_pop = DQ1d (memory spread
                                         minus memory error V AND sample noise v), block-pooled
  EBDFC-K0.4-DQG                         w* in the gauge only (aggregation pi)          [ablation DQ1e]
  EBDFC-K0.4-DQZ                         as -DQ but tau2_pop from the first-step z spread (the small net's -tz)
  ODFC-EMP / ODFC-DQ                     oracle exact DC toward sum pi th_hat / sum w*_true th_hat (true tau2, v):
                                         the implementable ideals of the pi target and of the DQ target
v_k = s2 / m_k is taken as known (n_k reported, s2 = the world's minibatch noise, as the other M0 rules assume).
Dev seeds only (WSEED in 7200-7299, not 7300).
"""
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "robust"))
sys.path.insert(0, os.path.join(HERE, "..", "optim"))
import osim  # noqa: E402
import bsim  # noqa: E402
from rexp import World3  # noqa: E402

MVARS = {"sn": (62.5, 25.0, 18.75, 12.5, 6.25),        # small net: n = (2000, 800, 600, 400, 200), B = 32
         "tiny": (62.5, 25.0, 18.75, 12.5, 1.5),       # 48-sample client
         "inf": (1e12,) * 5}
WARM = 5


class DQWorld(World3):
    def __init__(self, name, S, seed, m, h=0.6, hhet=0.0, hspread=0.0, D=1):
        super().__init__(name, S, seed, h=h, hhet=hhet, hspread=hspread, D=D)
        self.m = np.asarray(m, float)
        self.thpop = self.th
        rng = np.random.default_rng([seed, 3])
        self.v = self.s2[None, None, :] / self.m[None, :, None]                 # (1,K,d) gradient units
        e = rng.standard_normal(self.th.shape) * np.sqrt(self.v) / self.h
        self.th = self.thpop + e                                                 # training optimum (empirical)

    def F(self, th):
        tp = getattr(self, "thpop", self.th)
        e = th[:, None, :] - tp
        return 0.5 * np.einsum("k,skd,skd->s", self.c["pi"], self.h, e * e) / self.D


def dq_w(p, tau2, v, mask):
    """Thm DQ1 weights per (world, coordinate): p (1,K,1) or (S,K,d) constitutional weights, renormalised over mask."""
    pm = p * mask
    pm = pm / np.maximum(pm.sum(1, keepdims=True), 1e-300)
    dd = np.where(mask, 1.0 / (tau2 + v), 0.0)
    mu = (1 - (pm * tau2 * dd).sum(1, keepdims=True)) / np.maximum(dd.sum(1, keepdims=True), 1e-300)
    return np.where(mask, (pm * tau2 + mu) * dd, 0.0)


def make_dq(base, kq=0.4, mode="both", tz=False):
    """base 'cover' | 'ebdfc'; mode 'both' (aggregation + gauge) | 'gauge' (gauge only)."""
    rule0, corr0 = (osim.make_ebdfc_p(weights="pi", kq=kq) if base == "ebdfc" else (osim.rule_cover, None))

    def corr(state, world):
        if "dh" not in state:
            return 0.0
        dhl = state["lam"] * state["dh"]
        wg = state.get("wg")
        if wg is None:
            return corr0(state, world)
        return -(dhl - (wg * dhl).sum(1, keepdims=True))

    def rule(ctx):
        st, R, z, pi, world, t = ctx["state"], ctx["R"], ctx["z"], ctx["c"]["pi"], ctx["world"], ctx["t"]
        S, K, d = R.shape
        s2 = world.s2[None, None, :]
        v = np.broadcast_to(world.v, (S, K, d))
        p = pi[None, :, None]
        g0, has = rule0(ctx)                                    # memory update (ebdfc) / COVER direction
        if base == "ebdfc" and not tz:
            seen = st["n"] > 0
            Vpost = np.where(seen, st["V"] - kq * s2, 1e6)
            tau2 = osim.pooled_tau2_exact(st["dh"], Vpost + v, seen, pi, world.blk)
            if t >= WARM:
                st["wg"] = dq_w(p, tau2, v, seen)
        else:
            pm = p * R
            pm = pm / np.maximum(pm.sum(1, keepdims=True), 1e-300)
            zbar = (pm * z).sum(1, keepdims=True)
            Q = (pm * (z - zbar) ** 2).sum(1, keepdims=True)
            nz = (pm * (1 - pm) * (s2 + v)).sum(1, keepdims=True)
            dz = 1 - (pm ** 2).sum(1, keepdims=True)
            ok = R.sum(1, keepdims=True) >= 2
            if "zq" not in st:
                st["zq"] = np.zeros((S, 1, d)); st["zn"] = np.zeros((S, 1, d)); st["zd"] = np.zeros((S, 1, d))
            first = ok & (st["zd"] == 0)
            for key, val in (("zq", Q), ("zn", nz), ("zd", dz)):
                st[key] = np.where(first, val, np.where(ok, 0.9 * st[key] + 0.1 * val, st[key]))
            num = bsim._blockpool(st["zq"] - st["zn"], world.blk)
            den = bsim._blockpool(st["zd"], world.blk)
            tau2 = np.where(den > 1e-9, np.maximum(num / np.maximum(den, 1e-9), 0.0), 0.0)
            if base == "ebdfc" and t >= WARM:
                st["wg"] = dq_w(p, tau2, v, st["n"] > 0)
        st["tau2pop"] = tau2
        if mode == "gauge" or t < WARM:
            return g0, has
        w = dq_w(p, tau2, v, R)
        tot = w.sum(1)
        g = ctx["tau"] * (w * np.where(R, ctx["y"], 0)).sum(1) / np.where(has, tot, 1)
        st["w_last"] = w
        return g, has

    return rule, corr


def oracle(target):
    """exact DC toward sum_k w_k th_hat_k (common h): corrected gradient = h (x - target)."""
    def corr(state, world):
        S, K, d = world.th.shape
        p = world.c["pi"][None, :, None] * np.ones((S, K, d))
        if target == "dq":
            w = dq_w(p, world.t2[None, None, :], np.broadcast_to(world.v, (S, K, d)), np.ones((S, K, d), bool))
        else:
            w = p
        tgt = (w * world.th).sum(1, keepdims=True)
        return -(world.h * (tgt - world.th))
    return corr


def arm(name):
    if name == "COVER":
        return osim.rule_cover, {}
    if name == "EBDFC-K0.4":
        r, c = osim.make_ebdfc_p(weights="pi", kq=0.4); return r, dict(corr=c)
    if name == "COVER-DQ":
        r, c = make_dq("cover"); return r, {}
    if name == "EBDFC-K0.4-DQ":
        r, c = make_dq("ebdfc", 0.4, "both"); return r, dict(corr=c)
    if name == "EBDFC-K0.4-DQZ":
        r, c = make_dq("ebdfc", 0.4, "both", tz=True); return r, dict(corr=c)
    if name == "EBDFC-K0.4-DQG":
        r, c = make_dq("ebdfc", 0.4, "gauge"); return r, dict(corr=c)
    if name == "ODFC-EMP":
        return osim.rule_cover, dict(corr=oracle("emp"))
    if name == "ODFC-DQ":
        return osim.rule_cover, dict(corr=oracle("dq"))
    raise ValueError(name)


if __name__ == "__main__":
    # usage: dqsim.py WORLD h mvar lr0 D S ARM   (env WSEED, default 7210; run seed WSEED+1)
    wn, h, mv, lr0 = sys.argv[1], float(sys.argv[2]), sys.argv[3], float(sys.argv[4])
    D, S, an = int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    WS = int(os.environ.get("WSEED", "7210"))
    res = {}
    for es, be in osim.GRID:
        rule, kw = arm(an)
        res[(es, be)] = osim.run(DQWorld(wn, S, WS, MVARS[mv], h=h, D=D), rule, lr0=lr0, eta_s=es, beta=be,
                                 seed=WS + 1, **kw)
    esv = sorted({g[0] for g in osim.GRID}); bmax = max(g[1] for g in osim.GRID)
    tag = f"{wn} h={h} m={mv} lr0={lr0} D={D} S={S} seed={WS}"
    for mn, t0 in (("plain", None), ("PP2", -3)):
        get = (lambda r: (r["metric"], r["se"])) if t0 is None else (lambda r, t0=t0: r["pa"][t0])
        k = min(res, key=lambda k: get(res[k])[0])
        val, se = get(res[k])
        edge = k[0] in (esv[0], esv[-1]) or k[1] == bmax
        print(f"{tag} | {an} | {mn} | {val:.6f} ± {se:.6f} @ {k}{' EDGE' if edge else ''}", flush=True)
