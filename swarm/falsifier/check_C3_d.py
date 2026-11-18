"""C.3 sub-check (d): break each assumption in turn.  Usage: python check_C3_d.py d1|d2|d3|d4|d5
 d1 heterogeneous anisotropic H_k + cross-block coupling (local drift; full M0, exact engine), two drift strengths
 d2 non-RE offsets: fixed '5 domains' structures (exact_lin)
 d3 mis-specified t2, s2, R_HB by x0.1..x10 (RE J exact), PW-COVER alone and PW with allocation chosen by J-hat
 d4 finite T=40, decaying lr0/(1+t/20), start far from optimum (full M0 step engine), paired seeds
 d5 heavy-tailed noise (t3) and clip c=2 on (M0-lin MC)"""
import sys
import numpy as np
from m0_sim import make_world, Algo, simulate
from pw_cover import R_HB, make_agg, omega_table, nu_star, pw_weights, uniform_w, J
from exact_lin import excess
from c3_common import base_world, rules_for, re_draw, WORLDS, RHO

part = sys.argv[1]
w0 = base_world()
P = w0.P
isT = np.arange(P) >= w0.L - 2
ARM4 = [("COVER", "COVER", "uniform"), ("top-only", "top", "uniform"), ("PW-COVER", "COVER", "pw"), ("PW-top", "top", "pw")]


def inputs(world):
    t2l, s2l, t2t, s2t = WORLDS[world]
    return ({"T": t2t, "B": t2l}, {"T": s2t, "B": s2l}, np.where(isT, t2t, t2l), np.where(isT, s2t, s2l))


def mc_arms(w, t2, s2, R, eta, eta_s, beta, T, S, seed, engine, clip=None, decay=None, arms=ARM4, burn=0.5,
            th0=None):
    res = {}
    for name, alloc, kind in arms:
        al = Algo(arm="COVER" if alloc == "COVER" else "FedNova", lr0=eta, eta_s=eta_s, beta=beta, decay=decay,
                  clip=clip, aggregate=make_agg(w, alloc, RHO, t2, s2, R, rule=kind))
        r = simulate(w, al, T=T, S=S, seed=seed, part_seed=seed, engine=engine, keep_traj=(decay is not None),
                     rec_every=5, burn=burn, th0=th0)
        res[name] = r
    return res


if part == "d1":
    rng = np.random.default_rng(1900)
    for world in ("X", "H", "S1"):
        t2, s2, t2c, s2c = inputs(world)
        for lab, eta_mult in (("moderate drift (eta s_max lam<=0.5)", 1.0), ("strong drift (eta x4, eta_s /4)", 4.0)):
            for draw in range(2):
                w = make_world(seed=1900 + draw, L=12, d=1, top_k=2, gamma=0.3, h_het=1.0, lam=(0.2, 1.0), sigma=1.0)
                # RE offsets in gradient units through each client's own H_k is not defined; use theta-offsets with
                # the RE covariance (heterogeneity per coordinate t2c), centred.
                Z = rng.standard_normal((w.K, P)) * np.sqrt(t2c)
                w.th = Z - w.pi @ Z
                w.sigma = np.repeat(np.sqrt(s2c)[None], w.K, 0)
                h = float(np.mean([np.linalg.eigvalsh(Hk).mean() for Hk in w.H]))      # server's isotropic proxy
                eta = 0.19 / w.tau_eff / h * eta_mult
                R = R_HB(0.19, 0.9)
                res = mc_arms(w, t2, s2, R, eta, 1.0 / eta_mult, 0.9, T=3000, S=100, seed=1901, engine="exact")
                ex = {k: v["stat_excess"] for k, v in res.items()}
                base = min(ex["COVER"], ex["top-only"])
                print(f"d1 {world} {lab} draw {draw}: " + " ".join(f"{k}={v:.4f}" for k, v in ex.items()) +
                      f" | PW-COVER/min {ex['PW-COVER']/base:.3f} PW-top/min {ex['PW-top']/base:.3f}", flush=True)

if part == "d2":
    H = np.eye(P)
    eta, beta = 0.19 / w0.tau_eff, 0.9
    R = R_HB(0.19, beta)
    rng = np.random.default_rng(1902)
    for world in ("X", "H", "S1"):
        t2, s2, t2c, s2c = inputs(world)
        rules = {a: rules_for(w0, a, t2, s2, R) for a in ("COVER", "top")}
        sd = np.sqrt(t2c)
        structs = {
            "unique weak client 4 (code), others equal": np.vstack([np.zeros((4, P)), 3 * sd]),
            "two weak clients share a domain": np.vstack([np.zeros((3, P)), 2 * sd, 2 * sd]),
            "strong clients distinct, weak = mean": np.vstack([2 * sd, -2 * sd, 1 * sd, np.zeros((2, P))]),
            "5 orthogonal domains (one-hot blocks)": np.vstack([np.where(np.arange(P) % 5 == k, 2.2 * sd, 0)
                                                               for k in range(5)]),
            "lower-only heterogeneity on weak": np.vstack([np.zeros((3, P)), np.where(~isT, 2 * sd, 0),
                                                           np.where(~isT, -2 * sd, 0)]),
            "top-only heterogeneity on weak": np.vstack([np.zeros((3, P)), np.where(isT, 2 * sd, 0),
                                                         np.where(isT, -2 * sd, 0)]),
        }
        for lab, G in structs.items():
            th = G - w0.pi @ G
            ex = {name: excess(w0, H, th, s2c, alloc, RHO, rules[alloc][kind], eta, 1.0, beta)["total"]
                  for name, alloc, kind in ARM4}
            base = min(ex["COVER"], ex["top-only"])
            print(f"d2 {world} [{lab}]: " + " ".join(f"{k}={v:.4f}" for k, v in ex.items()) +
                  f" | PW-COVER/min {ex['PW-COVER']/base:.3f} PW-top/min {ex['PW-top']/base:.3f}", flush=True)

if part == "d3":
    def Jtot(alloc, kind, t2, s2, R, t2h=None, s2h=None, Rh=None):
        t2h, s2h, Rh = t2h or t2, s2h or s2, Rh or R
        tot = 0.0
        for g, nc in (("T", 2), ("B", 10)):
            Pm, N = omega_table(w0, alloc, g, RHO)
            if kind == "pw":
                W = pw_weights(N, nu_star(Pm, N, t2h[g], s2h[g], Rh, w0.pi), t2h[g], s2h[g], Rh, w0.pi)
            else:
                W = uniform_w(N, w0.pi)
            tot += nc * J(Pm, N, W, t2[g], s2[g], R, w0.pi)
        return tot
    mults = (0.1, 0.3, 1.0, 3.0, 10.0)
    for world in ("X", "H", "S1"):
        t2, s2, _, _ = inputs(world)
        for R in (0.33, 1.0, 3.0, 10.0):
            base = min(Jtot("COVER", "u", t2, s2, R), Jtot("top", "u", t2, s2, R))
            worst_c, worst_sel, cells = 0, 0, []
            for mt in mults:
                for ms in mults:
                    for mr in mults:
                        t2h = {g: v * mt for g, v in t2.items()}
                        s2h = {g: v * ms for g, v in s2.items()}
                        Rh = R * mr
                        jc = Jtot("COVER", "pw", t2, s2, R, t2h, s2h, Rh)
                        jt = Jtot("top", "pw", t2, s2, R, t2h, s2h, Rh)
                        # allocation picked by the server's estimated objective (J-hat with its own inputs)
                        jhc = Jtot("COVER", "pw", t2h, s2h, Rh)
                        jht = Jtot("top", "pw", t2h, s2h, Rh)
                        sel = jc if jhc <= jht else jt
                        # theorem (iv) gate: candidates {COVER, top-only, PW-COVER, PW-top} ranked by J-hat
                        cand = {"C": (Jtot("COVER", "u", t2h, s2h, Rh), Jtot("COVER", "u", t2, s2, R)),
                                "T": (Jtot("top", "u", t2h, s2h, Rh), Jtot("top", "u", t2, s2, R)),
                                "PC": (jhc, jc), "PT": (jht, jt)}
                        gate = min(cand.values(), key=lambda v: v[0])[1]
                        single = sum(m != 1.0 for m in (mt, ms, mr)) <= 1
                        worst_c = max(worst_c, jc / base)
                        worst_sel = max(worst_sel, sel / base)
                        cells.append((mt, ms, mr, jc / base, sel / base, gate / base, single))
            bad = [c for c in cells if c[5] > 1 + 1e-12]
            wg = max(cells, key=lambda c: c[5])
            ws1 = max((c for c in cells if c[6]), key=lambda c: c[3])
            print(f"d3 {world} true R={R}: worst PW-COVER/min(base) {worst_c:.3f}; worst PW-alloc-by-Jhat/min(base) "
                  f"{worst_sel:.3f}; GATE (iv) worst {wg[5]:.3f} at (t2x,s2x,Rx)={wg[:3]}, cells gate>base "
                  f"{len(bad)}/{len(cells)}; single-input misspec worst PW-COVER {ws1[3]:.3f} at {ws1[:3]}", flush=True)

if part == "d4":
    rng = np.random.default_rng(1903)
    for world in ("X", "H", "S1"):
        t2, s2, t2c, s2c = inputs(world)
        for hp, a0 in (((1.0, 0.5), 1.0), ((0.3, 0.5), 1.0), ((1.0, 0.0), 0.5)):
            w = base_world()
            Z = rng.standard_normal((w.K, P)) * np.sqrt(t2c)
            mu = rng.standard_normal(P) * np.sqrt(0.62)          # common start-point gradient (mu2_low ~ 6.2e-6 x 1e5)
            w.th = Z - w.pi @ Z - mu                              # theta* = -mu (H = I), start theta0 = 0
            w.sigma = np.repeat(np.sqrt(s2c)[None], w.K, 0)
            eta = a0 / (hp[0] * w.tau_eff)
            R = R_HB(a0, hp[1])
            res = mc_arms(w, t2, s2, R, eta, hp[0], hp[1], T=40, S=400, seed=1904, engine="step", decay=20.0, burn=2)
            fin = {}
            for k, r in res.items():
                idx = [list(r["rec_t"]).index(t) for t in (24, 29, 34, 39)]
                fin[k] = r["traj"][idx].mean(0)                    # per seed, mean of last 4 evals (code's metric)
            base_k = "COVER" if fin["COVER"].mean() <= fin["top-only"].mean() else "top-only"
            line = " ".join(f"{k}={v.mean():.4f}" for k, v in fin.items())
            dpc = fin["PW-COVER"] - fin[base_k]
            print(f"d4 {world} hp={hp} a0h={a0}: {line} | PW-COVER - best base ({base_k}) = {dpc.mean():+.4f} "
                  f"± {dpc.std()/np.sqrt(len(dpc)):.4f}  PW wins {np.mean(dpc < 0):.2f} of seeds", flush=True)

if part == "d5":
    rng = np.random.default_rng(1905)
    eta, beta = 0.19 / w0.tau_eff, 0.9
    R = R_HB(0.19, beta)
    for world in ("X", "H", "S1"):
        t2, s2, t2c, s2c = inputs(world)
        for noise, clip in (("gauss", None), ("t3", None), ("gauss", 2.0), ("t3", 2.0)):
            w = base_world()
            w.H = np.repeat(np.eye(P)[None], w.K, 0)
            Z = rng.standard_normal((w.K, P)) * np.sqrt(t2c)
            w.th = Z - w.pi @ Z
            w.sigma = np.repeat(np.sqrt(s2c)[None], w.K, 0)
            w.noise = noise
            res = mc_arms(w, t2, s2, R, eta, 1.0, beta, T=3000, S=100, seed=1906, engine="lin", clip=clip)
            ex = {k: v["stat_excess"] for k, v in res.items()}
            base = min(ex["COVER"], ex["top-only"])
            print(f"d5 {world} noise={noise} clip={clip}: " + " ".join(f"{k}={v:.4f}" for k, v in ex.items()) +
                  f" | PW-COVER/min {ex['PW-COVER']/base:.3f} PW-top/min {ex['PW-top']/base:.3f}", flush=True)
