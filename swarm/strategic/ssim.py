"""ssim.py -- M0-DQ with one strategic client (02_math/12_strategic_clients.md, 2026-11-26). Dev seeds only (8200-8299).

World: swarm/dq/dqsim.DQWorld (GPT-2 law, finite client samples 'sn'). One client `a` is the attacker. It wants the
shared model pulled toward its own (empirical) optimum th_a. The loop is a copy of swarm/optim/osim.run (cover
allocation, same rng stream) with attack hooks; the defences are server rules.

Attacks (12 §1):
  none     honest
  nlie     reports n_a = 1e9 (v_a ~ 0)                                    [channel i]
  nslie    nlie + reports s2_a x 1e4 (inflates V_a in the tau2 noise term) [channel i, DQ capture S2]
  scale5   multiplies its report y_a by 5 (claims 1/5 of its steps)        [channel ii]
  step1    runs (and reports) a single local step whenever present          [channel ii]
  rate     always present, never crashes                                    [channel iii]
  ybias    y_a += 3 tau sign(theta - th_a)  (persistent report bias)        [S0a]
  zbias    z_a += 3 tau sign(theta - th_a), y honest (applies its correction) [channel iv, S6 self-cancelling case]
  zfree    zbias + ignores its own correction (uncorrected local SGD)       [channel iv]
  fake3    exaggeration: trains toward th_a + 3 (th_a - theta_t) (consistent lie in z and y) [S8]
Arms:
  COVER, COVER-CLIP (centred report clip), DC (= EBDFC-K0.4, COVER+DC), DC-SAFE (DC + report clip + offset clip),
  DC-DQ (COVER+DC+DQ, self-reported n and s2), DC-DQC2 (+ cap w <= 2 pi), DC-DQ-SAFE (cap 2 + server-side s2 + both clips)
Measures per (world, arm, attack), at the honest-tuned (eta_s, beta) of that arm:
  F    = F_pi excess (population objective, plain iterate, mean over t in 25..40)  -> honest clients' loss
  om   = attacker's effective weight: regression of theta_t - thbar_{-a} on th_a - thbar_{-a} over worlds and coordinates
         (per block, top/low), thbar_{-a} = pi-mean of the other clients' population optima
  ledger: attacker's mean realised aggregation share (W), memory lever (M), corrected-first-step consistency (C), with
          the max over honest clients for comparison (12 §7).
usage: ssim.py WORLD ATTACKER ARM [tune|eval ES BE]   env WSEED (default 8200), S, D
"""
import os
import sys
import json
import warnings
import numpy as np

warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "dq"))
sys.path.insert(0, os.path.join(HERE, "..", "robust"))
sys.path.insert(0, os.path.join(HERE, "..", "optim"))
import osim  # noqa: E402
from dqsim import DQWorld, MVARS, WARM  # noqa: E402
from qsim import rule_cover  # noqa: E402

KQ = 0.4
ATTACKS = ["none", "nlie", "nslie", "scale5", "step1", "rate", "ybias", "zbias", "zfree", "fake3", "fakes1", "fakes3", "uniq4"]
ARMS = ["COVER", "COVER-CLIP", "DC", "DC-GATE", "DC-SAFE", "DC-DQ", "DC-DQC2", "DC-DQ-GATE", "DC-DQ-SAFE"]
EVALS = (25, 30, 35, 40)


def dq_w_cap(p, tau2, v, mask, cap=None, iters=6):
    """Thm DQ1 weights, optionally box-capped w <= cap * p (water-filling on mu, 10 Cor DQ1b(iv) / 12 Thm S4)."""
    pm = p * mask
    pm = pm / np.maximum(pm.sum(1, keepdims=True), 1e-300)
    dd = np.where(mask, 1.0 / (tau2 + v), 0.0)
    capped = np.zeros(np.broadcast_shapes(pm.shape, dd.shape), bool)
    for _ in range(iters if cap is not None else 1):
        free = mask & ~capped
        cm = (np.where(capped, cap * pm, 0.0)).sum(1, keepdims=True) if cap is not None else 0.0
        mu = (1 - cm - (np.where(free, pm * tau2 * dd, 0.0)).sum(1, keepdims=True)) / \
            np.maximum(np.where(free, dd, 0.0).sum(1, keepdims=True), 1e-300)
        w = np.where(free, (pm * tau2 + mu) * dd, 0.0)
        if cap is None:
            return np.where(mask, w, 0.0)
        w = np.where(capped, cap * pm, w)
        new = mask & (w > cap * pm * (1 + 1e-12))
        if not (new & ~capped).any():
            break
        capped = capped | new
    return np.where(mask, np.minimum(w, cap * pm), 0.0)


def centred_clip(y, R, kap=3.0):
    """per coordinate: y_k <- med_R + clip(y_k - med_R, +-kap*1.4826*MAD_R) over this round's reporters (>= 3)."""
    yn = np.where(R, y, np.nan)
    med = np.nanmedian(yn, axis=1, keepdims=True)
    mad = np.nanmedian(np.abs(yn - med), axis=1, keepdims=True) * 1.4826
    ok = (R.sum(1, keepdims=True) >= 3)
    lim = kap * np.maximum(mad, 1e-12)
    yc = med + np.clip(y - med, -lim, lim)
    return np.where(ok & R, yc, y)


def offset_clip(dh, seen, kap=3.0):
    """memory ceiling: dh_k <- med + clip(dh_k - med, +-kap*1.4826*MAD) over seen clients (>= 3)."""
    dn = np.where(seen, dh, np.nan)
    with np.errstate(all="ignore"):
        med = np.nanmedian(dn, axis=1, keepdims=True)
        mad = np.nanmedian(np.abs(dn - med), axis=1, keepdims=True) * 1.4826
    ok = seen.sum(1, keepdims=True) >= 3
    lim = kap * np.maximum(np.nan_to_num(mad), 1e-12)
    med = np.nan_to_num(med)
    return np.where(ok & seen, med + np.clip(dh - med, -lim, lim), dh)


def make_arm(name):
    base = "cover" if name.startswith("COVER") else "dc"
    clip_y = name in ("COVER-CLIP", "DC-SAFE", "DC-DQ-SAFE")
    clip_off = name in ("DC-SAFE", "DC-DQ-SAFE")
    dq = "DQ" in name
    cap = 2.0 if name in ("DC-DQC2", "DC-DQ-GATE", "DC-DQ-SAFE") else None
    safe_s2 = name in ("DC-DQ-GATE", "DC-DQ-SAFE")
    gate = name in ("DC-GATE", "DC-SAFE", "DC-DQ-GATE", "DC-DQ-SAFE")
    rule0, corr0 = (osim.make_ebdfc_p(weights="pi", kq=KQ) if base == "dc" else (rule_cover, None))

    def corr(state, world):
        if "dh" not in state:
            return 0.0
        dhl = state["lam"] * state["dh"]
        wg = state.get("wg")
        if wg is None:
            return corr0(state, world)
        return -(dhl - (wg * dhl).sum(1, keepdims=True))

    def rule(ctx):
        st, R, pi, world, t = ctx["state"], ctx["R"], ctx["c"]["pi"], ctx["world"], ctx["t"]
        S, K, d = R.shape
        if gate:                                                    # consistency gate (12 §7, ledger used actively)
            zc = ctx["z"] + ctx["cv"]
            ys = (ctx["y"] - zc) / np.sqrt(world.s2)[None, None, :]
            if "gY" not in st:
                st["gY"] = np.zeros((S, K, d)); st["gC"] = np.zeros((S, K)); st["gn"] = np.zeros((S, K))
            Rk = R[:, :, 0]
            zn = np.where(R, zc, np.nan)
            med = np.nanmedian(zn, axis=1, keepdims=True)
            cst = np.nan_to_num(np.nanmean((zn - med) ** 2 / world.s2[None, None, :], axis=2))
            st["gY"] = np.where(R, 0.8 * st["gY"] + 0.2 * ys, st["gY"])
            st["gC"] = np.where(Rk, 0.8 * st["gC"] + 0.2 * cst, st["gC"])
            st["gn"] = st["gn"] + Rk
            sy = np.abs(st["gY"]).mean(2); sc = st["gC"]
            ok = st["gn"] >= 3
            fy = ok & (sy > np.maximum(3 * np.median(sy, 1, keepdims=True), 0.5))
            fc = ok & (sc > np.maximum(3 * np.median(sc, 1, keepdims=True), 2.0))
            st["fy"], st["fc"] = fy, fc
            R = R & ~fy[:, :, None]
            ctx["R"] = R
        if clip_y:
            ctx["y"] = centred_clip(ctx["y"], R)
        p = pi[None, :, None]
        w = p * R
        if base == "cover":
            g, has = rule_cover(ctx)
        else:
            g, has = rule0(ctx)
            seen = st["n"] > 0
            if clip_off:
                st["dh"] = offset_clip(st["dh"], seen)
            if gate:                                                # C-flagged: memory frozen at the others' centre
                fc = st["fc"][:, :, None] & seen
                po = pi[None, :, None] * seen * ~fc
                cen = (po * st["dh"]).sum(1, keepdims=True) / np.maximum(po.sum(1, keepdims=True), 1e-300)
                st["dh"] = np.where(fc, cen, st["dh"])
            if dq:
                s2 = world.s2[None, None, :]
                rep = st["rep"]                                     # reported (m_k, s2-ratio_k), (1,K,1) each
                srat = np.ones_like(rep["srat"]) if safe_s2 else rep["srat"]
                vrep = s2 * srat / rep["m"]
                Vpost = np.where(seen, st["V"] - KQ * s2, 1e6) * srat
                tau2 = osim.pooled_tau2_exact(st["dh"], Vpost + vrep, seen, pi, world.blk)
                st["tau2pop"] = tau2
                if t >= WARM:
                    st["wg"] = dq_w_cap(p, tau2, vrep, seen, cap)
                    w = dq_w_cap(p, tau2, vrep, R, cap)
                    tot = w.sum(1)
                    g = ctx["tau"] * (w * np.where(R, ctx["y"], 0)).sum(1) / np.where(has, tot, 1)
        tot = np.maximum(w.sum(1, keepdims=True), 1e-300)
        st["led_w"] = st.get("led_w", 0) + (w / tot).mean(2)        # realised aggregation share per client
        return g, has

    return rule, (corr if base == "dc" else None)


def run(world, arm, attack, a_idx, lr0=0.2, decay=20.0, eta_s=1.0, beta=0.5, T=40, seed=0):
    rule, corr = make_arm(arm)
    c, S, K, d = world.c, world.S, world.K, world.d
    rng = np.random.default_rng([seed, 7])
    pi, p, q, s, weak, rho = c["pi"], c["p"], c["q"], c["s"], c["weak"], c["rho"]
    tau_eff = float(pi @ s)
    th = np.zeros((S, d)); m = np.zeros((S, d))
    state = {"eta_s": eta_s, "beta": beta, "lr0": lr0, "decay": decay}
    mrep = np.array(world.m, float); srat = np.ones(K)
    if attack in ("nlie", "nslie"):
        mrep[a_idx] = 1e9
    if attack == "nslie":
        srat[a_idx] = 1e4
    state["rep"] = {"m": mrep[None, :, None], "srat": srat[None, :, None]}
    sd = np.sqrt(world.s2)
    tau_sd = np.sqrt(world.t2)[None, :]                             # per-coordinate tau (gradient units)
    tha = world.th[:, a_idx, :].copy()                               # attacker's (empirical) optimum
    pio = pi.copy(); pio[a_idx] = 0; pio = pio / pio.sum()
    if attack in ("fakes1", "fakes3"):                               # static exaggeration, oracle knowledge (worst case)
        kap = float(attack[-1])
        world.th[:, a_idx] = tha + kap * (tha - np.einsum("k,skd->sd", pio, world.th))
    if attack == "uniq4":                                            # HONEST control: a genuinely unique-domain client
        for arr in (world.th, world.thpop):
            arr[:, a_idx] = arr[:, a_idx] + 3.0 * (arr[:, a_idx] - np.einsum("k,skd->sd", pio, arr))
        tha = world.th[:, a_idx, :].copy()
        world.thstar = np.einsum("k,skd->sd", pi, world.thpop)
        world.Fstar = world.F(world.thstar)
    rec, ths = [], []
    led_m = np.zeros((S, K)); led_c = np.zeros((S, K)); nled = 0
    pop = world.thpop
    thh = np.einsum("k,skd->sd", pio, pop)                           # honest-only optimum (common h within a world)
    def Fhon(x):
        e = x[:, None, :] - pop
        return 0.5 * np.einsum("k,skd,skd->s", pio, world.h, e * e) / world.D
    Fh0 = Fhon(thh)
    rech = []
    for t in range(T + 1):
        if t in EVALS:
            rec.append(world.F(th) - world.Fstar); ths.append(th.copy()); rech.append(Fhon(th) - Fh0)
        if t == T:
            break
        lr = lr0 / (1.0 + t / decay)
        state["world_ref"] = world; state["t"] = t
        U = rng.random((S, K))
        a = np.tile(s, (S, 1)).astype(int)
        a[:, weak] = np.floor(rho * s[weak] + U[:, weak]).astype(int)
        pres = rng.random((S, K)) < p
        crash = rng.random((S, K)) < q
        f = rng.random((S, K))
        if attack == "rate":
            pres[:, a_idx] = True; crash[:, a_idx] = False
        a = np.where(crash, np.floor(f * a).astype(int), a)
        a = np.where(pres, a, 0)
        if attack == "step1":
            a[:, a_idx] = np.minimum(a[:, a_idx], 1)
        rep = a > 0
        x = np.repeat(th[:, None, :], K, 1)
        amax = int(a.max())
        cv = corr(state, world) if corr is not None else 0.0
        cv = np.broadcast_to(cv, (S, K, d)).copy() if np.ndim(cv) else np.zeros((S, K, d))
        if attack == "zfree":
            cv[:, a_idx] = 0.0
        if attack == "fake3":
            world.th[:, a_idx] = tha + 3.0 * (tha - th)
        z = np.zeros((S, K, d))
        for j in range(amax):
            act = (j < a)[:, :, None]
            gr = world.h * (x - world.th) + sd * rng.standard_normal((S, K, d))
            if j == 0:
                z = gr.copy()
            x = np.where(act, x - lr * (gr + cv), x)
        if attack == "fake3":
            world.th[:, a_idx] = tha
        ar = np.maximum(a, 1)[:, :, None]
        y = (th[:, None, :] - x) / (lr * ar)
        push = 3.0 * tau_sd * np.sign(th - tha)
        if attack == "scale5":
            y[:, a_idx] *= 5.0
        if attack == "ybias":
            y[:, a_idx] += push
        if attack in ("zbias", "zfree"):
            z[:, a_idx] += push
        R = np.repeat(rep[:, :, None], d, 2)
        # ledger C: corrected first-step gradient agreement, (z_k - v_k) vs reporters' median, in noise units
        zc = np.where(R, z + cv, np.nan)
        with np.errstate(all="ignore"):
            medz = np.nanmedian(zc, axis=1, keepdims=True)
            cst = np.nanmean((zc - medz) ** 2 / world.s2[None, None, :], axis=2)
        led_c += np.nan_to_num(cst) * rep;
        ctx = dict(y=y, R=R, a=a, z=z, cv=cv, th=th, lr=lr, t=t, tau=tau_eff, c=c, state=state, world=world, alloc="cover",
                   kw={})
        g, has = rule(ctx)
        if "dh" in state:                                            # ledger M: memory lever pi_k lam_k |dh_k - centre|
            dh, lam = state["dh"], state["lam"]
            wg = state.get("wg"); wg = pi[None, :, None] if wg is None else wg
            cen = (wg * lam * dh).sum(1, keepdims=True)
            led_m += (pi[None, :, None] * np.abs(lam * dh - cen) / np.sqrt(world.t2 + world.s2)[None, None, :]).mean(2)
        nled += 1
        m = np.where(has, beta * m - lr * g, m)
        th = np.where(has, th + eta_s * m, th)
        bad = ~np.isfinite(th).all(1) | (np.abs(th).max(1) > 1e6)
        th[bad] = 1e6
    F = np.mean(rec, 0)
    # effective weight of the attacker (true population optima), per block
    rest = np.einsum("k,skd->sd", pio, pop)
    xa = pop[:, a_idx, :] - rest
    om = {}
    for b, nm in ((0, "top"), (1, "low")):
        cols = world.blk == b
        yv = np.mean([tt[:, cols] for tt in ths], 0) - rest[:, cols]
        ok = np.abs(yv).max(1) < 1e5
        om[nm] = float((xa[ok][:, cols] * yv[ok]).sum() / (xa[ok][:, cols] ** 2).sum())
    W = state["led_w"] / T
    Mled = led_m / max(nled, 1)
    Cled = led_c / np.maximum(1, nled)
    hon = [k for k in range(K) if k != a_idx]

    def ledsum(L):
        return dict(att=float(L[:, a_idx].mean()), hon_max=float(L[:, hon].mean(0).max()),
                    flag=float((L[:, a_idx] > L[:, hon].max(1)).mean()))
    fl = {k: float(state[k][:, a_idx].mean()) for k in ("fy", "fc") if k in state}
    flh = {k + "_hon": float(state[k][:, hon].mean()) for k in ("fy", "fc") if k in state}
    return dict(flags=fl, flags_hon=flh, F=float(np.mean(F)), Fse=float(np.std(F) / np.sqrt(S)),
                Fh=float(np.mean(rech)), om=om,
                W=ledsum(W), M=ledsum(Mled), C=ledsum(Cled), Wall=W.mean(0).round(4).tolist())


if __name__ == "__main__":
    wn, ai, arm = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    mode = sys.argv[4]
    WS = int(os.environ.get("WSEED", "8200"))
    S = int(os.environ.get("S", "400")); D = int(os.environ.get("D", "16"))
    mk = lambda: DQWorld(wn, S, WS, MVARS["sn"], h=0.6, D=D)
    if mode == "tune":
        best = None
        for es, be in osim.GRID:
            r = run(mk(), arm, "none", ai, eta_s=es, beta=be, seed=WS + 1)
            if best is None or r["F"] < best[0]:
                best = (r["F"], es, be)
        esv = sorted({g[0] for g in osim.GRID})
        edge = best[1] in (esv[0], esv[-1]) or best[2] == 0.9
        print(json.dumps(dict(world=wn, arm=arm, seed=WS, F=best[0], es=best[1], be=best[2], edge=edge)), flush=True)
    else:
        es, be = float(sys.argv[5]), float(sys.argv[6])
        for att in ATTACKS:
            r = run(mk(), arm, att, ai, eta_s=es, beta=be, seed=WS + 1)
            r.update(world=wn, arm=arm, attacker=ai, attack=att, seed=WS, es=es, be=be)
            print(json.dumps(r), flush=True)
