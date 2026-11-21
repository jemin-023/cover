"""diag_baw.py -- realised Prop-W (BAW_10) aggregation weights per client (lower block, mean over worlds and the last
10 rounds, full-presence rounds only) and residual variance rho2, at each base world's tuned point."""
import warnings; warnings.filterwarnings("ignore")
import bsim
from bsim import *
log = []
orig = bsim.rule_cover
for wn, (es, be) in (("X", (0.1, .5)), ("H", (0.1, .5)), ("S1", (0.035, .8))):
    rule, corr = make_bdfc(0.05, "bma", pool=True, weights="baw", Rh=10.0)
    W = []
    def wrapped(ctx, rule=rule, W=W):
        g, has = rule(ctx)
        st, R, a, pi, s2 = ctx["state"], ctx["R"], ctx["a"], ctx["c"]["pi"], ctx["world"].s2[None, None, :]
        if ctx["t"] >= 30:
            pr = pi[None, :, None] * R; prn = pr / np.maximum(pr.sum(1, keepdims=True), 1e-12)
            res = (1 - st["lam"]) ** 2 * st["tau2"] + st["lam"] ** 2 * np.minimum(st["V"], 1e3)
            rho2 = (prn * res).sum(1, keepdims=True); qk = s2 / (np.maximum(a, 1)[:, :, None] * 10.0)
            den = np.where(R, 1 / (rho2 + qk), 0); hn = (1 - (prn * rho2 * den).sum(1, keepdims=True)) / den.sum(1, keepdims=True)
            w = np.where(R, (prn * rho2 + hn) * den, 0)
            full = R[:, :, -1].all(1)
            W.append((w[full, :, -1].mean(0), rho2[full, 0, -1].mean()))
        return g, has
    run(World2(wn, 300, 6000, D=16), wrapped, eta_s=es, beta=be, seed=6001, corr=corr)
    wm = np.mean([x[0] for x in W], 0); r2 = np.mean([x[1] for x in W])
    print(f"{wn:2s}: lower-block weights (clients 0..4, steps 40/20/10/4/2 nominal) {np.round(wm, 3)}  rho2 {r2:.4f}"
          f"  max share {wm.max():.2f}")
