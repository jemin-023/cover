"""C.3 sub-check (c): adversarial search.
 c1 (inside the theorem: RE-averaged J, exact formula verified in b1): random + Nelder-Mead over participation law,
    pi, rho, t2_g, s2_g, R.  Targets: (i) J(PW-COVER) - J(COVER) <= 0 ; (ii) min(J_PWC, J_PWT) - min(J_C, J_T) <= 0;
    and the ratio J(PW-COVER)/min(J_C, J_T) (PW-COVER used alone, no allocation choice).
 c2 (outside: per-instance fixed offsets, exact_lin): maximise excess(PW arm)/min(excess COVER, excess top) over the
    offset matrix (norm fixed) by L-BFGS-B from random starts.  Usage: python check_C3_c.py c1|c2"""
import sys
import numpy as np
from scipy.optimize import minimize
from m0_sim import make_world
from pw_cover import omega_table, nu_star, pw_weights, uniform_w, J, R_HB
from exact_lin import excess
from c3_common import base_world, rules_for, re_draw, WORLDS, RHO

part = sys.argv[1]


def Jtot(w, alloc, rule_kind, t2, s2, R, rho):
    tot = 0.0
    for g, nc in (("T", 2), ("B", 10)):
        P, N = omega_table(w, alloc, g, rho)
        if rule_kind == "pw":
            nu = nu_star(P, N, t2[g], s2[g], R, w.pi)
            W = pw_weights(N, nu, t2[g], s2[g], R, w.pi)
        else:
            W = uniform_w(N, w.pi)
        tot += nc * J(P, N, W, t2[g], s2[g], R, w.pi)
    return tot


def decode(x, s):
    sig = lambda v: 1 / (1 + np.exp(-v))
    box = lambda v, lo, hi: lo + (hi - lo) * sig(v)            # bounded box: no degenerate corners
    x = np.r_[x[:8], 3 * np.tanh(x[8:13] / 3), x[13], box(x[14:18], -6, 4), box(x[18], -2.5, 4)]
    p = np.r_[1.0, 0.2 + 0.8 * sig(x[0:4])]
    q = np.r_[0.0, 0.5 * sig(x[4:8])]
    pi = np.exp(x[8:13]); pi /= pi.sum()
    rho = 0.05 + 0.95 * sig(x[13])
    t2 = {"T": np.exp(x[14]), "B": np.exp(x[15])}
    s2 = {"T": np.exp(x[16]), "B": np.exp(x[17])}
    R = np.exp(x[18])
    w = make_world(seed=1800, K=5, L=12, d=1, s=s, p=p, q=q, pi=pi, sigma=1.0)
    return w, rho, t2, s2, R


def scores(x, s):
    w, rho, t2, s2, R = decode(x, s)
    JC, JT = Jtot(w, "COVER", "u", t2, s2, R, rho), Jtot(w, "top", "u", t2, s2, R, rho)
    JPC, JPT = Jtot(w, "COVER", "pw", t2, s2, R, rho), Jtot(w, "top", "pw", t2, s2, R, rho)
    base = min(JC, JT)
    return dict(i=(JPC - JC) / abs(JC), ii=(min(JPC, JPT) - base) / abs(base), ratio=JPC / base, JC=JC, JT=JT,
                JPC=JPC, JPT=JPT)


if part == "c1":
    rng = np.random.default_rng(1801)
    best = {"i": (-np.inf, None), "ii": (-np.inf, None), "ratio": (-np.inf, None)}
    for it in range(1500):
        s = np.r_[rng.integers(8, 41), rng.integers(2, 21), rng.integers(2, 11), rng.integers(1, 5), rng.integers(1, 3)]
        x = rng.standard_normal(19) * np.r_[[1.5] * 13, 1.0, [2.5] * 4, 1.5]
        sc = scores(x, s)
        for k in best:
            if sc[k] > best[k][0]:
                best[k] = (sc[k], (x, s))
    print("random search 1500: max rel (J_PWC - J_C) =", f"{best['i'][0]:.3e}", " max rel (min PW - min base) =",
          f"{best['ii'][0]:.3e}", " max J_PWC/min(J_C,J_T) =", f"{best['ratio'][0]:.3f}", flush=True)
    for k in ("i", "ii", "ratio"):
        x0, s = best[k][1]
        r = minimize(lambda x: -scores(x, s)[k], x0, method="Nelder-Mead", options=dict(maxiter=1500, xatol=1e-4,
                                                                                         fatol=1e-10))
        sc = scores(r.x, s)
        w, rho, t2, s2, R = decode(r.x, s)
        print(f"Nelder-Mead on target {k}: value {sc[k]:.4e}  (J_C {sc['JC']:.4g} J_T {sc['JT']:.4g} J_PWC "
              f"{sc['JPC']:.4g} J_PWT {sc['JPT']:.4g}); instance s={s.tolist()} p={np.round(w.p,3).tolist()} "
              f"q={np.round(w.q,3).tolist()} pi={np.round(w.pi,3).tolist()} rho={rho:.3f} t2={ {g: round(v,4) for g,v in t2.items()} } "
              f"s2={ {g: round(v,4) for g,v in s2.items()} } R={R:.3g}", flush=True)

if part == "c2":
    w = base_world()
    P = w.P
    isT = np.arange(P) >= w.L - 2
    H = np.eye(P)
    eta, beta = 0.19 / w.tau_eff, 0.9
    R = R_HB(0.19, beta)
    rng = np.random.default_rng(1802)
    for world in (sys.argv[2:] or ["X", "H", "S1"]):
        t2l, s2l, t2t, s2t = WORLDS[world]
        t2, s2 = {"T": t2t, "B": t2l}, {"T": s2t, "B": s2l}
        t2c, s2c = np.where(isT, t2t, t2l), np.where(isT, s2t, s2l)
        rules = {a: rules_for(w, a, t2, s2, R) for a in ("COVER", "top")}
        # allocation the method would pick on RE grounds (theorem (ii)): smaller J
        JPC = Jtot(w, "COVER", "pw", t2, s2, R, RHO)
        JPT = Jtot(w, "top", "pw", t2, s2, R, RHO)
        pick = "COVER" if JPC <= JPT else "top"
        ref = re_draw(w, t2c, rng, H)
        nrm = np.linalg.norm(ref)

        def ratio(v, arm_alloc=pick, scale=1.0):
            th = v.reshape(w.K, P)
            th = th - w.pi @ th
            th = th / np.linalg.norm(th) * nrm * scale
            eC = excess(w, H, th, s2c, "COVER", RHO, rules["COVER"]["uniform"], eta, 1.0, beta)["total"]
            eT = excess(w, H, th, s2c, "top", RHO, rules["top"]["uniform"], eta, 1.0, beta)["total"]
            eP = excess(w, H, th, s2c, arm_alloc, RHO, rules[arm_alloc]["pw"], eta, 1.0, beta)["total"]
            return eP / min(eC, eT)
        # random per-instance draws (RE) first
        rr = [ratio(re_draw(w, t2c, rng, H).ravel()) for _ in range(300)]
        print(f"{world}: PW-{pick} per-instance ratio over 300 RE draws: mean {np.mean(rr):.3f} max {np.max(rr):.3f} "
              f"P(ratio>1) {np.mean(np.array(rr) > 1):.3f}", flush=True)
        worst = 0
        for start in range(2):
            for scale in (0.3, 1.0, 3.0):
                v0 = re_draw(w, t2c, rng, H).ravel()
                r = minimize(lambda v: -ratio(v, scale=scale), v0, method="L-BFGS-B", options=dict(maxiter=40))
                worst = max(worst, -r.fun)
                print(f"  {world} adversarial offsets start {start} scale x{scale}: ratio {-r.fun:.3f}", flush=True)
        print(f"{world}: WORST per-instance ratio PW-{pick}/min(COVER, top) = {worst:.3f}", flush=True)
