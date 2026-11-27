"""psim.py -- COVER+DC under secure aggregation and differential privacy, M0 (02_math/13_privacy_secagg.md, 2026-11-26).

Dev seeds only (M0 block 8300-8399). The loop is swarm/optim/osim.run (cover allocation, same rng stream); this file
only supplies server rules. The server-side reference COVER+DC is osim.make_ebdfc_p(weights='pi', kq=0.4) itself.

SecAgg arms: the server function sees ONLY public metadata (reporter set R_t, pi, s2, q) and secure sums over the
round's reporters. Client state (offset memory dh_k, its Kalman variance V_k, its lambda_k) lives on the client.
  SA-X  client-side memory, tau2 from delta-maintained sums, gauge G = sum_k pi_k lam_k dh_k computed by an ORACLE
        from all memories (not SecAgg-implementable; it isolates the gauge: must equal DC to rounding, Thm P2/P3)
  SA-L  as SA-X, gauge maintained from reporters' deltas (absent clients enter with their lambda at last report)
  SA-P  pooled lambda (one lambda per block for all seen clients), gauge = lam * A1 (exact from secure sums)
  SA-C  centred memory: common gradient estimate weighted by pi_k * gain_k, so A1 = sum pi dh == 0 and the gauge is 0;
        pooled lambda; tau2 needs one secure SCALAR per block. This is the arm used under client-level DP.
  SA-0  per-client lambda, no gauge (ablation)
Record-level DP (noise inflation): env-free option s2mult m: minibatch noise s2 -> m*s2 in the world;
  '-naive' rules keep using the base s2 in V and tau2, aware rules use m*s2 (08 T3 with sigma^2 folded in).
Client-level DP (distributed Gaussian noise on the secure sums, replace-one sensitivity, zCDP accounting):
  COVER-DP     per-client clip of y (L2, C_y), noise on sum pi y
  SA-C-DP / SA-C-DPn   aware / naive. Releases per round: sum pi g y (no: sum pi y), sum pi g_k w_k (w = z - dh,
               clipped C_w), sum pi (|dh_new|^2 - |dh_old|^2)_b / D (memory projected to radius C_d per block).
  Clip norms: 90th percentiles of an honest run (calibrate). eps is the worst client's (client 0 reports every round).
usage: psim.py tune WORLD ARM [eps] [s2mult]      -> best (eta_s, beta) on WSEED
       psim.py eval WORLD ARM ES BE [eps] [s2mult] -> metric on WSEED (use a different seed than tuning)
env WSEED (8300), S (400), D (16)
"""
import os
import sys
import json
import math
import warnings
import numpy as np

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "optim"))
import osim  # noqa: E402
import bsim  # noqa: E402
from qsim import rule_cover  # noqa: E402

KQ = 0.4
T_ROUNDS = 40
DELTA = 1e-5
FRAC = {"y": 0.6, "w": 0.35, "a2": 0.05}          # zCDP budget split of SA-C-DP (dev default)
# Block D (client-level DP) grid, 2026-11-27: the first run tuned to the smallest eta_s = 0.007 of osim.GRID for eps <= 30.
# Seven smaller server steps are added (down to 1e-4); everything else as osim.GRID. eta_s = 0 (no training, F = F(theta_0))
# is reported separately as a reference by run.py (job 'Z'), since at eps <= 3 the optimum is the no-training limit.
ES_D = (0.0001, 0.0002, 0.0005, 0.001, 0.002, 0.003, 0.005)
GRID_D = [(es, be) for be in (0.0, 0.5, 0.8, 0.9) for es in ES_D + tuple(sorted({g[0] for g in osim.GRID}))]


def grid_for(eps):
    """server-step grid: GRID_D under client-level DP (eps not None), osim.GRID otherwise."""
    return GRID_D if eps is not None else osim.GRID


def rho_of_eps(eps, delta=DELTA):
    """zCDP rho giving (eps, delta)-DP via eps = rho + 2 sqrt(rho log(1/delta)) (Bun-Steinke 2016, Prop 1.3)."""
    L = math.log(1.0 / delta)
    return (math.sqrt(L + eps) - math.sqrt(L)) ** 2


def eps_of_rho(rho, delta=DELTA):
    return rho + 2 * math.sqrt(rho * math.log(1.0 / delta))


def l2clip(v, C):
    nrm = np.sqrt((v * v).sum(-1, keepdims=True))
    return v * np.minimum(1.0, C / np.maximum(nrm, 1e-300))


def blockproj(v, C, blk):
    out = v.copy()
    for b in (0, 1):
        idx = blk == b
        nrm = np.sqrt((v[..., idx] ** 2).sum(-1, keepdims=True))
        out[..., idx] = v[..., idx] * np.minimum(1.0, C[b] / np.maximum(nrm, 1e-300))
    return out


def make_sa(gauge="exact", pooled=False, centred=False, s2_rule=None, dp=None, calib=None):
    """SecAgg COVER+DC.  gauge in {'exact' (oracle), 'lag', 'zero'}; pooled: one lambda; centred: gain-weighted c-hat.
    dp: None or dict(sy, sw, s2n, Cy, Cw, Cd, aware, rng). calib: dict to collect norms (honest run)."""

    def corr(state, world):
        if "dh" not in state:
            return 0.0
        return -(state["lam"] * state["dh"] - state["G"])

    def rule(ctx):
        st, R, z, pi, world, t = ctx["state"], ctx["R"], ctx["z"], ctx["c"]["pi"], ctx["world"], ctx["t"]
        S, K, d = R.shape
        blk = world.blk
        s2 = (world.s2 if s2_rule is None else s2_rule)[None, None, :]
        if "dh" not in st:
            st["dh"] = np.zeros((S, K, d)); st["n"] = np.zeros((S, K, d)); st["V"] = np.full((S, K, d), 1e6)
            st["lam"] = np.zeros((S, K, d)); st["G"] = np.zeros((S, 1, d))
            st["A1"] = np.zeros((S, 1, d)); st["A2"] = np.zeros((S, 1, d))
            st["Gc"] = np.zeros((S, K, d))                     # each client's last contribution to the lagged gauge
            # per-seed (per-deployment) accumulators. FIX 2026-11-27: gvar and nush were scalars / a K-vector averaged
            # over the S simulated seeds, so each seed's aware rule used the other seeds' metadata (kappa-hat from S*t
            # rounds instead of t). Now each seed sees only its own history.
            st["gvar"] = np.zeros((S, 1, d)); st["nush"] = np.zeros((S, K)); st["nr"] = 0
        dh = st["dh"]
        wr = pi[None, :, None] * R                            # public
        tot = wr.sum(1, keepdims=True)                        # pi(R), public
        # ---- pass 1: COVER aggregation of y from the secure sum ------------------------------------------------
        y = ctx["y"]
        if dp is not None:
            y = l2clip(y, dp["Cy"])
        Sy = (wr * np.where(R, y, 0)).sum(1)
        if dp is not None:
            Sy = Sy + dp["sy"] * dp["rng"].standard_normal(Sy.shape)
        has = tot[:, 0] > 0
        g = ctx["tau"] * Sy / np.where(has, tot[:, 0], 1)
        if calib is not None:
            calib.setdefault("y", []).append(np.sqrt((ctx["y"] ** 2).sum(-1))[R[:, :, 0]])
        # ---- memory update (client side), common-gradient estimate from a secure sum ---------------------------
        Ru = R & (R.sum(1, keepdims=True) >= 2)
        n = st["n"] + Ru
        pn = wr / np.where(tot > 0, tot, 1)
        Robs = s2 * (1 - 2 * pn + (pn ** 2).sum(1, keepdims=True))
        P = st["V"]
        gain = np.where(Ru, np.where(n == 1, 1.0, P / np.maximum(P + Robs, 1e-300)), 0.0)
        w = z - dh                                            # corrected first-step gradient (client side)
        if calib is not None:
            calib.setdefault("w", []).append(np.sqrt((w ** 2).sum(-1))[Ru[:, :, 0]])
        if centred:
            cw = pi[None, :, None] * gain                     # public weights (gain is a metadata function)
            if dp is not None:
                w = l2clip(w, dp["Cw"])
                den0 = cw.sum(1, keepdims=True)
                if dp["aware"]:                               # fold the c-hat noise into the observation noise
                    sc2 = dp["sw"] ** 2 / np.maximum(den0, 1e-12) ** 2
                    Robs = Robs + np.where(den0 > 0, sc2, 0.0)
                    gain = np.where(Ru, np.where(n == 1, 1.0, P / np.maximum(P + Robs, 1e-300)), 0.0)
                    cw = pi[None, :, None] * gain
            den = cw.sum(1, keepdims=True)
            Sw = (cw * np.where(Ru, w, 0)).sum(1, keepdims=True)
            if dp is not None:
                xi = dp["sw"] * dp["rng"].standard_normal(Sw.shape)
                Sw = Sw + np.where(den > 0, xi, 0.0)
                st["gvar"] = st["gvar"] + dp["sw"] ** 2 * (den > 0)       # Gamma_t of doc 13 P6c, per seed
            chat = Sw / np.where(den > 0, den, 1)
        else:
            Sw = (wr * np.where(R, w, 0)).sum(1, keepdims=True)
            chat = Sw / np.where(tot > 0, tot, 1)
        Vpost = np.where(Ru, np.where(n == 1, Robs, (1 - gain) * P), P)
        new = dh + gain * (w - chat)                          # = dh + gain (e - dh), e = z - chat
        if dp is not None:
            new = np.where(Ru, blockproj(new, dp["Cd"], blk), dh)
        # ---- pass 2: delta-maintained memory sums (secure sums over reporters) ---------------------------------
        pk_ = pi[None, :, None]
        dA1 = (pk_ * np.where(Ru, new - dh, 0)).sum(1, keepdims=True)
        dA2 = bsim._blockpool((pk_ * np.where(Ru, new ** 2 - dh ** 2, 0)).sum(1, keepdims=True), blk)
        if dp is not None:
            nz = dp["s2n"] * dp["rng"].standard_normal((S, 1, 2))
            dA2 = dA2 + np.where(blk[None, None, :] == 0, nz[:, :, :1], nz[:, :, 1:])
        st["A1"] = st["A1"] + dA1; st["A2"] = st["A2"] + dA2
        st["dh"] = dh = new
        st["n"] = n
        if calib is not None:
            for b in (0, 1):
                nb = np.sqrt((dh[..., blk == b] ** 2).sum(-1))[n[:, :, 0] > 0]
                calib.setdefault("d%d" % b, []).append(nb)
        seen = n > 0
        # ---- tau2 from sums (public V) ------------------------------------------------------------------------
        pks = pk_ * seen
        ps = pks.sum(1, keepdims=True)
        p = pks / np.maximum(ps, 1e-12)
        Vq = np.where(seen, Vpost, 1e6)
        A1n = (0.0 * st["A1"]) if centred else st["A1"]       # centred: A1 == 0 by construction (no release)
        dbar2 = bsim._blockpool((A1n / np.maximum(ps, 1e-12)) ** 2, blk)
        if centred and dp is not None and dp["aware"]:
            dbar2 = dbar2 + st["gvar"] / np.maximum(ps, 1e-12) ** 2
        Qb = st["A2"] / np.maximum(ps, 1e-12) - dbar2
        Vt = bsim._blockpool((p * (1 - p) * np.minimum(Vq, 1e3)).sum(1, keepdims=True), blk)
        den = bsim._blockpool(1 - (p ** 2).sum(1, keepdims=True), blk)
        tau2 = np.where(den > 1e-9, np.maximum((Qb - Vt) / np.maximum(den, 1e-9), 0.0), 0.0)
        st["tau2"] = tau2
        st["V"] = V = np.where(seen, Vpost + KQ * s2, 1e6)
        # ---- lambda and gauge ----------------------------------------------------------------------------------
        if pooled:
            Vbar = bsim._blockpool((p * np.minimum(V, 1e3)).sum(1, keepdims=True), blk)
            extra = 0.0
            if centred and dp is not None and dp["aware"]:
                st["nush"] = st["nush"] + pn[:, :, 0]; st["nr"] += 1
                nu = st["nush"] / st["nr"]
                kap = np.maximum(((nu - pi[None, :]) ** 2).sum(1), 1e-3)[:, None, None]
                extra = st["gvar"] / kap
            # FIX 2026-11-27 (SA-P divergence). Before any client of a block has been seen (pi_seen = 0: e.g. a seed whose
            # first round has a lone reporter, so Ru is empty) tau2 = 0 and Vbar = 0, and lb = 0/0 = NaN. lam was masked
            # by `seen`, but the gauge G = lb * A1 = NaN * 0 = NaN reached EVERY client's correction, local SGD went NaN
            # and the seed was pinned to the 1e6 sentinel for the rest of the run (F ~ 1.5e9 after averaging over S).
            # Convention (doc 13 P4b): lambda-bar := 0 while pi_seen = 0 (then A1 = 0 and G = 0 for any lambda-bar).
            # SA-C was unaffected only because its gauge is set to 0 without using lb.
            vden = tau2 + Vbar + extra
            ok = ps > 0
            lb = np.where(ok, tau2 / np.where(ok, vden, 1.0), 0.0)
            st["lam"] = np.where(seen, lb, 0.0)
            st["G"] = np.zeros((S, 1, d)) if centred else lb * st["A1"]
        else:
            lam = np.where(seen, tau2 / (tau2 + V), 0.0)
            st["lam"] = lam
            if gauge == "exact":
                st["G"] = (pk_ * lam * dh).sum(1, keepdims=True)
            elif gauge == "lag":
                cnew = np.where(Ru, lam * dh, st["Gc"])
                st["G"] = st["G"] + (pk_ * (cnew - st["Gc"])).sum(1, keepdims=True)
                st["Gc"] = cnew
            else:
                st["G"] = np.zeros((S, 1, d))
        return g, has

    return rule, corr


def make_cover_dp(dp):
    def rule(ctx):
        y = l2clip(ctx["y"], dp["Cy"])
        R, pi = ctx["R"], ctx["c"]["pi"]
        wr = pi[None, :, None] * R
        tot = wr.sum(1)
        Sy = (wr * np.where(R, y, 0)).sum(1) + dp["sy"] * dp["rng"].standard_normal(tot.shape)
        has = tot > 0
        return ctx["tau"] * Sy / np.where(has, tot, 1), has
    return rule, None


CALIB = {}
CALIB_SEED = 8300          # clip norms from an honest run on the TUNE seed, also when evaluating on 8310


def calibrate(wn, seed, S, D):
    """Clip norms from an honest SA-C run at (eta_s, beta) = (0.3, 0.5): C_y, C_w, C_d = 90th percentiles (low clip bias;
    a deployment would use a private quantile estimate, Andrew et al. 2021)."""
    key = (wn, seed)
    if key not in CALIB:
        cal = {}
        rule, corr = make_sa(pooled=True, centred=True, calib=cal)
        osim.run(osim.World2(wn, S, seed, h=0.6, D=D), rule, corr=corr, eta_s=0.3, beta=0.5, seed=seed + 1,
                 pa_t0=(0,))
        cat = {k: np.concatenate(v) for k, v in cal.items()}
        CALIB[key] = dict(Cy=float(np.quantile(cat["y"], .9)), Cw=float(np.quantile(cat["w"], .9)),
                          Cd=(float(np.quantile(cat["d0"], .9)), float(np.quantile(cat["d1"], .9))))
    return CALIB[key]


def build(arm, wn, eps, s2mult, seed, S, D, world):
    """returns (rule, corr). eps=None: no client-level DP."""
    pi_max = 0.2
    if s2mult != 1.0:
        world.s2 = world.s2 * s2mult
    s2_naive = world.s2 / s2mult
    naive = arm.endswith("-naive")
    base = arm[:-6] if naive else arm
    s2r = s2_naive if naive else None
    if base == "COVER":
        return rule_cover, None
    if base == "DC":
        if naive:
            raise ValueError("DC-naive: use SA-X-naive (identical to DC with base s2)")
        return osim.make_ebdfc_p(weights="pi", kq=KQ)
    if base in ("COVER-DP", "SA-C-DP", "SA-C-DPn"):
        cal = calibrate(wn, CALIB_SEED, S, D)              # FIX 2026-11-27: was the run's own seed (eval seed in-sample)
        rho_r = rho_of_eps(eps) / T_ROUNDS                   # client 0 reports every round: worst case
        rng = np.random.default_rng([seed, 11])
        if base == "COVER-DP":
            sy = 2 * pi_max * cal["Cy"] / math.sqrt(2 * rho_r)
            return make_cover_dp(dict(sy=sy, Cy=cal["Cy"], rng=rng))
        sy = 2 * pi_max * cal["Cy"] / math.sqrt(2 * FRAC["y"] * rho_r)
        sw = 2 * pi_max * cal["Cw"] / math.sqrt(2 * FRAC["w"] * rho_r)
        sens2 = 2 * pi_max * math.sqrt(sum((c * c / D) ** 2 for c in cal["Cd"]))
        s2n = sens2 / math.sqrt(2 * FRAC["a2"] * rho_r)
        dp = dict(sy=sy, sw=sw, s2n=s2n, Cy=cal["Cy"], Cw=cal["Cw"], Cd=cal["Cd"], aware=(base == "SA-C-DP"), rng=rng)
        return make_sa(pooled=True, centred=True, dp=dp)
    spec = {"SA-X": dict(gauge="exact"), "SA-L": dict(gauge="lag"), "SA-0": dict(gauge="zero"),
            "SA-P": dict(pooled=True), "SA-C": dict(pooled=True, centred=True)}[base]
    return make_sa(s2_rule=s2r, **spec)


def run_one(wn, arm, es, be, seed, S, D, eps=None, s2mult=1.0):
    world = osim.World2(wn, S, seed, h=0.6, D=D)
    rule, corr = build(arm, wn, eps, s2mult, seed, S, D, world)
    out = osim.run(world, rule, corr=corr, eta_s=es, beta=be, seed=seed + 1, pa_t0=(0,))
    return out


if __name__ == "__main__":
    mode, wn, arm = sys.argv[1], sys.argv[2], sys.argv[3]
    WS = int(os.environ.get("WSEED", "8300"))
    S = int(os.environ.get("S", "400")); D = int(os.environ.get("D", "16"))
    rest = sys.argv[4:]
    if mode == "tune":
        eps = float(rest[0]) if len(rest) > 0 and rest[0] != "inf" else None
        s2m = float(rest[1]) if len(rest) > 1 else 1.0
        best = None
        grid = grid_for(eps)
        for es, be in grid:
            r = run_one(wn, arm, es, be, WS, S, D, eps, s2m)
            if best is None or r["metric"] < best[0]:
                best = (r["metric"], es, be)
        esv = sorted({g[0] for g in grid})
        edge = best[1] in (esv[0], esv[-1]) or best[2] == 0.9
        print(json.dumps(dict(world=wn, arm=arm, eps=eps, s2mult=s2m, seed=WS, F=best[0], es=best[1], be=best[2],
                              edge=edge)), flush=True)
    else:
        es, be = float(rest[0]), float(rest[1])
        eps = float(rest[2]) if len(rest) > 2 and rest[2] != "inf" else None
        s2m = float(rest[3]) if len(rest) > 3 else 1.0
        r = run_one(wn, arm, es, be, WS, S, D, eps, s2m)
        print(json.dumps(dict(world=wn, arm=arm, eps=eps, s2mult=s2m, seed=WS, es=es, be=be, F=r["metric"],
                              se=r["se"])), flush=True)
