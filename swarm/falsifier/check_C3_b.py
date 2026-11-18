"""C.3 sub-check (b): (b0) my exact per-instance evaluator vs literal Monte Carlo (m0_sim, lin engine and full M0
engine), (b1) RE average of exact per-instance excess vs the prover's J formula, (b2) arms in regimes
X/H/S1-like at R_HB=1 plus extreme corners.  Usage: python check_C3_b.py b0|b1|b2"""
import sys
import json
import numpy as np
from m0_sim import Algo, simulate
from pw_cover import R_HB
from exact_lin import excess
from c3_common import base_world, rules_for, J_pred, re_draw, ARMS, WORLDS, RHO

part = sys.argv[1]
w = base_world()
P = w.P
isT = np.arange(P) >= (w.L - 2)
ncoord = {"T": int(isT.sum()), "B": int((~isT).sum())}


def setup(world, alpha_h=0.19, beta=0.9, eta_s=1.0, scale=None):
    t2l, s2l, t2t, s2t = WORLDS[world] if scale is None else scale
    t2 = {"T": t2t, "B": t2l}
    s2 = {"T": s2t, "B": s2l}
    t2c = np.where(isT, t2t, t2l)
    s2c = np.where(isT, s2t, s2l)
    eta = alpha_h / (eta_s * w.tau_eff)
    R = R_HB(alpha_h, beta)
    return t2, s2, t2c, s2c, eta, R


def arm_rule(alloc, kind, t2, s2, R):
    return rules_for(w, alloc, t2, s2, R)[kind]


def mc_agg(alloc, kind, t2, s2, R):
    from pw_cover import make_agg
    return make_agg(w, alloc, RHO, t2, s2, R, rule=kind)


if part == "b0":
    rng = np.random.default_rng(1701)
    H = np.eye(P)
    for world in ("X", "S1"):
        t2, s2, t2c, s2c, eta, R = setup(world)
        th = re_draw(w, t2c, rng, H)
        w.H = np.repeat(H[None], w.K, 0)
        w.th = th
        w.sigma = np.repeat(np.sqrt(s2c)[None], w.K, 0)
        for name, alloc, kind in ARMS[:4]:
            ex = excess(w, H, th, s2c, alloc, RHO, arm_rule(alloc, kind, t2, s2, R), eta, 1.0, 0.9)["total"]
            al = Algo(arm="COVER" if alloc == "COVER" else "FedNova", lr0=eta, eta_s=1.0, beta=0.9,
                      aggregate=mc_agg(alloc, kind, t2, s2, R))
            r = simulate(w, al, T=4000, S=200, seed=1702, engine="lin", keep_traj=False, burn=0.25)
            r2 = simulate(w, al, T=4000, S=200, seed=1703, engine="step", keep_traj=False, burn=0.25)
            print(f"{world} {name:9s} exact(M0-lin) {ex:.5f}  MC lin {r['stat_excess']:.5f} "
                  f"(ratio {r['stat_excess']/ex:.3f})  MC full-M0 {r2['stat_excess']:.5f} (ratio {r2['stat_excess']/ex:.3f})",
                  flush=True)

if part == "b1":
    rng = np.random.default_rng(1704)
    H = np.eye(P)
    for world in ("X", "H", "S1"):
        t2, s2, t2c, s2c, eta, R = setup(world)
        acc = {a[0]: [] for a in ARMS}
        for i in range(400):
            th = re_draw(w, t2c, rng, H)
            for name, alloc, kind in ARMS:
                acc[name].append(excess(w, H, th, s2c, alloc, RHO, arm_rule(alloc, kind, t2, s2, R), eta, 1.0, 0.9)["total"])
        for name, alloc, kind in ARMS:
            v = np.array(acc[name])
            jp = J_pred(w, alloc, arm_rule(alloc, kind, t2, s2, R), t2, s2, R, ncoord)
            print(f"{world} {name:14s} RE-avg exact {v.mean():.5f} ± {v.std()/20:.5f}   J-formula {jp:.5f}  "
                  f"ratio {v.mean()/jp:.3f}", flush=True)

if part == "b2":
    out = []
    rng = np.random.default_rng(1705)
    H = np.eye(P)
    regimes = [("X R=1", "X", 0.19, 0.9, None), ("H R=1", "H", 0.19, 0.9, None), ("S1 R=1", "S1", 0.19, 0.9, None),
               ("X R=0.33 (ah=1.5,b=0)", "X", 1.5, 0.0, None), ("H R=99 (ah=.02,b=0)", "H", 0.02, 0.0, None),
               ("corner t2>>s2", "X", 0.19, 0.9, (10.0, 0.01, 10.0, 0.01)),
               ("corner t2=0 (iid)", "X", 0.19, 0.9, (1e-9, 1.0, 1e-9, 0.1)),
               ("corner top-only-friendly t2_low=0", "X", 0.19, 0.9, (1e-9, 1.0, 1.0, 0.1)),
               ("corner ah=1.9 b=0 near edge", "H", 1.9, 0.0, None)]
    for lab, world, ah, beta, sc in regimes:
        t2, s2, t2c, s2c, eta, R = setup(world, ah, beta, scale=sc)
        res = {}
        for name, alloc, kind in ARMS:
            rule = arm_rule(alloc, kind, t2, s2, R)
            vals = [excess(w, H, re_draw(w, t2c, np.random.default_rng([1705, i]), H), s2c, alloc, RHO, rule, eta, 1.0,
                           beta)["total"] for i in range(200)]
            res[name] = float(np.mean(vals))
        best_base = min(res["COVER"], res["top-only"])
        line = f"[{lab}] R_HB={R:.2f} " + " ".join(f"{k}={v:.4g}" for k, v in res.items()) + \
            f" | PW-COVER/min(base)={res['PW-COVER']/best_base:.3f} PW-top/min(base)={res['PW-top']/best_base:.3f}"
        print(line, flush=True)
        out.append(dict(regime=lab, R=R, **res))
    json.dump(out, open("check_C3_b2.json", "w"), indent=1)
