"""EB-DFC on the small net (2026-11-22): does the M0 method survive a real (nonlinear) network?

Arms (all on the 16-64-64-8 small net, exact-core adapters, worlds of harness.py):
  FedNova   top-only weak clients, FedNova-pi, server heavy ball            (the old reference)
  COVER     weak clients run s//2 full-depth steps (= harness "FedNova+deep"), FedNova-pi, heavy ball
  EBDFC     COVER + empirical-Bayes drift-free control (02_math/08 §3-5, swarm/optim/osim.make_ebdfc_p 'pi'):
            offsets from first-step minibatch gradients at the server point, memory gain max(1/n, 0.05), exact pooled
            tau^2 per layer, shrinkage lam_k = tau^2/(tau^2+V_k), local runs use g - (lam_k dh_k - sum_j pi_j lam_j dh_j)
  EBDFC-W   EBDFC with Prop-W bias-aware weights, horizon R = 10 (osim 'baw')  -- the M0 recommended training rule
Each arm is evaluated twice from the same run: the plain iterate and the PP2 deployment
  Sbar_t = sum_{s<=t} eta_s (s+1)^2 S_s / sum eta_s (s+1)^2  (eta_s = local lr of round s).
Protocol as harness.py: server (lr, momentum) tuned per world, arm and deployment on seeds 100-102 (mean uniform
test xent of the last 4 evals); evaluated on paired seeds. Noise variance per layer is estimated from the half-batch
difference of the first local step (free).
usage: python dfc_smallnet.py SEED0 NSEEDS OUT.json [worlds...]
"""
import os
import sys
import json
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from multiprocessing import Pool  # noqa: E402
import numpy as np  # noqa: E402
import smallnet as sm  # noqa: E402
import harness as h  # noqa: E402

ARMS = ["FedNova", "COVER", "EBDFC", "EBDFC-W"]   # variants: EBDFC[-W][-g<gmin>][-a<age>][-k<r>|-ka[<rho>]]
# -k<r>: drift-aware Kalman memory with fixed drift q = r*s2 per round; -ka: q = kappa_l * M_t (M_t = mean-square
# server movement of round t), kappa_l estimated online from consecutive reports (02_math/09_drift_aware_memory.md)
DEPLOYS = ("plain", "PP2")
GRID = h.MOM_GRID
GMIN, RH = 0.05, 10.0
DIAG = None                      # set to a list to record per-round EB statistics (diagnostics only)
# Data-quantity (COVER+DQ, 02_math/10) suffixes, combinable with COVER and EBDFC arms:
#   -dq    target weights w* = (pi tau2 + mu)/(tau2 + v_k) (Thm DQ1), v_k = B s2bar_k / n_k (per-sample variance / n_k),
#          tau2 = sample-noise-debiased heterogeneity (DQ1d); used in the aggregation AND (EBDFC) the DC gauge mean
#   -dqg   w* in the DC gauge mean only (aggregation keeps pi)            [ablation, 02_math/10 DQ1e]
#   -dqa   w* in the gauge; aggregation (1 - lbar) w* + lbar pi, lbar = pi-mean shrinkage of the layer's reporters
#          (DQ1e: the aggregation weights matter only through the uncorrected (1 - lambda) part)
#   -dqn   data-proportional weights n_k / sum n in aggregation and gauge   [control: the "dominated" end]
#   -dqc<c> w* with the hard cap w_k <= c pi_k (water-filling on mu)
#   -tz    (with a dq mode on EBDFC) tau2_pop from the same-round first-step z spread (noise s2 + v measured), as
#          the COVER arms do, instead of the memory spread minus V + v (the Kalman V is inflated by q -> tau2 = 0)
#   -rr    local minibatches drawn without replacement (per-client reshuffled permutation, own rng stream; DQ2)
#          Lemma DQ2 guarantees less report noise than with replacement only when eta*h <= 1 in every direction
#          (Lean DataQuantity.cpath_dq2); for 1 < eta*h < 2 the filter weights alternate in sign and WOR can be WORSE
#          (dq2_counterexample: a=2, B=1, n=6, eta*h=3/2 -> 29/80 vs 5/16). Corrected 2026-11-25; check in
#          code/check_review_2026_11_25.py section E. The rng stream continues across rounds (not a fresh permutation
#          per round), so the DQ2 formula is approximate here (exact for a fresh permutation).
DQ_WARM = 5                      # rounds with pi weights before w* is used (tau2pop not yet estimated)
DQ_EWMA = 0.9                    # EWMA factor of the per-client s2 and (COVER arms) of the z-spread moments
N_DEFAULT = sm.N_TRAIN.copy()
DQ_N = np.array([3000, 400, 200, 100, 50])
DQ_WORLDS = {            # quantity-skew worlds (02_math/10 §6); base world for harness.setup, then overrides
    "Q": dict(base="S2", N=DQ_N, TAU=[10] * 5, LOWEST=[0] * 5, AVAIL=[0.8] * 5, MIDDROP=[0.0] * 5, SPEC=[0.35] * 5),
    "Q0": dict(base="S1", N=DQ_N, TAU=[10] * 5, LOWEST=[0] * 5, AVAIL=[0.8] * 5, MIDDROP=[0.0] * 5, SPEC=[0.0] * 5),
    "QS": dict(base="S2", N=DQ_N),
}


def setup_world(world):
    """harness.setup plus the DQ worlds; always resets N_TRAIN (pool workers are reused across worlds)."""
    sm.N_TRAIN = N_DEFAULT.copy()
    if world not in DQ_WORLDS:
        out = h.setup(world)
    else:
        c = DQ_WORLDS[world]
        out = h.setup(c["base"])
        sm.N_TRAIN = np.array(c["N"])
        for key in ("TAU", "AVAIL", "MIDDROP"):
            if key in c:
                setattr(sm, key, np.array(c[key], dtype=type(c[key][0])))
        if "LOWEST" in c:
            sm.LOWEST = list(c["LOWEST"])
        if "SPEC" in c:
            sm.SPEC = list(c["SPEC"])
    sm.N_FRAC = sm.N_TRAIN / sm.N_TRAIN.sum()
    return out


def dq_weights(pi_s, tau2, v_s, cap=None):
    """Thm DQ1 weights on a subset (pi_s renormalised inside); optional cap w <= cap * pi (water-filling)."""
    p = np.asarray(pi_s, float); p = p / p.sum()
    d = 1.0 / (tau2 + np.asarray(v_s, float))
    mu = (1 - float((p * tau2 * d).sum())) / d.sum()
    w = (p * tau2 + mu) * d
    if cap is None or np.all(w <= cap * p + 1e-15):
        return w
    lo, hi = mu, mu + 1.0
    f = lambda m: float(np.minimum(cap * p, (p * tau2 + m) * d).sum())
    while f(hi) < 1:
        hi = mu + 2 * (hi - mu)
    for _ in range(100):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if f(m) < 1 else (lo, m)
    w = np.minimum(cap * p, (p * tau2 + hi) * d)
    return w / w.sum()


def local(core, S, k, steps, lr, train, rng, corr, lowest, sampler=None):
    """Plain local SGD on the core with gradient g - v_k (corr = -v_k per layer, or None).
    Returns delta, reports {l: y} (path-average corrected gradient), z {l: first-step raw minibatch gradient},
    s2 {l: per-coordinate minibatch-gradient noise variance estimated at step 0}."""
    X, y = train[k]
    Sk = [s.copy() for s in S]
    z, s2 = {}, {}
    for s in range(steps):
        idx = rng.integers(0, len(y), sm.BATCH) if sampler is None else sampler(k)
        hb = sm.BATCH // 2
        W = core.weights(Sk)
        _, ga = sm.loss_grads(W, X[idx[:hb]], y[idx[:hb]], lowest)
        _, gb = sm.loss_grads(W, X[idx[hb:]], y[idx[hb:]], lowest)
        for l in range(lowest, sm.L):
            da, db = core.grad(ga[l], l), core.grad(gb[l], l)
            g = 0.5 * (da + db)
            if s == 0:
                z[l] = g.copy()
                s2[l] = float(np.mean((da - db) ** 2) / 4)
            if corr is not None:
                g = g + corr[l]
            Sk[l] = Sk[l] - lr * g
    reps = {l: -(Sk[l] - S[l]) / (lr * steps) for l in range(lowest, sm.L)}
    return reps, z, s2


def run(world, arm, seed, hp, T=200, lr0=0.15, decay=60.0, eval_every=5):
    outage, depart = setup_world(world)
    sm.PI = np.full(sm.K, 1 / sm.K)
    pi = sm.PI
    W0, train, test, _ = sm.make_world(seed)
    rng = np.random.default_rng(seed + 11)
    U, V = sm.core_bases(W0, train, rng)
    core = sm.Core(W0, U, V)
    L, K = sm.L, sm.K
    S = [np.zeros((U[l].shape[1], V[l].shape[1])) for l in range(L)]
    present, drop, frac = sm.schedule(seed, T, outage, depart)
    tau_eff = float(pi @ sm.TAU)
    _, slr, mom = hp
    plain_step = slr == 1.0 and mom == 0.0
    buf = [np.zeros_like(s) for s in S]
    dfc = arm.startswith("EBDFC")
    baw = arm.startswith("EBDFC-W")
    gmin = float(arm.split("-g")[1].split("-")[0]) if "-g" in arm else GMIN
    age = int(arm.split("-a")[1]) if "-a" in arm else None      # drop offsets of clients absent > age rounds
    kal = arm.split("-k")[1].split("-")[0] if "-k" in arm else None  # drift-aware (Kalman) memory, 02_math/09
    kada = kal is not None and kal.startswith("a")               # -ka: q_l,t = kappa_l * M_t, kappa_l online
    kr = None if (kal is None or kada) else float(kal)          # -k<r>: q_l = r * s2_l per round (fixed)
    KRHO = float(kal[1:]) if (kada and len(kal) > 1) else 0.99   # -ka<rho>: EWMA factor of the kappa estimate
    kap_num = np.zeros(L); kap_den = np.zeros(L); kap = np.zeros(L); s2last = np.zeros(L)
    e_prev = [[None] * L for _ in range(K)]; r_prev = np.zeros((K, L)); m_prev = np.zeros((K, L)); Mcum = 0.0
    mm = float(arm.split("-m")[1].split("-")[0]) if "-m" in arm else None  # -m<r>: multiple-model memory (09 §8b)
    QM = (0.0, mm if mm is not None else 0.0)                    # models: no drift, drift q = r*s2
    dhM = [[[np.zeros_like(S[l]) for l in range(L)] for _ in range(K)] for _ in QM]
    VM = np.full((len(QM), K, L), 1e6); logmu = np.log(np.full((L, len(QM)), 1.0 / len(QM))); MEPS = 0.05
    last = np.full((K, L), -10 ** 9)
    dh = [[np.zeros_like(S[l]) for l in range(L)] for _ in range(K)]
    nn = np.zeros((K, L)); Vv = np.full((K, L), 1e6); lam = np.zeros((K, L)); tau2 = np.zeros(L)
    num = [lr0 * s.copy() for s in S]; den = lr0                 # PP2 sums, s = 0 term (eta_0 (0+1)^2 S_0)
    dqm = None                                                   # data-quantity mode (02_math/10)
    for tag, mode in (("-dqg", "gauge"), ("-dqa", "adapt"), ("-dqn", "data"), ("-dqc", "cap"), ("-dq", "both")):
        if tag in arm:
            dqm = mode
            break
    dqcap = float(arm.split("-dqc")[1].split("-")[0]) if dqm == "cap" else None
    dq_agg = dqm in ("both", "data", "cap", "adapt")
    dq_gauge = dfc and dqm is not None
    nk = sm.N_TRAIN.astype(float)
    s2bar = np.full((K, L), np.nan); tau2pop = np.zeros(L)
    zq = np.zeros(L); zn = np.zeros(L); zd = np.zeros(L)        # COVER-dq: EWMA moments of the first-step z spread

    def vk(l):
        return sm.BATCH * s2bar[:, l] / nk                       # sample-noise variance per coordinate, Thm DQ1

    def dqw(ks, l):
        """target weights on client subset ks for layer l (pi for clients without an s2 estimate yet)."""
        ks = list(ks)
        if dqm == "data":
            w = nk[ks]; return w / w.sum()
        v = vk(l)[ks]
        ok = np.isfinite(v)
        p = np.array([pi[k] for k in ks]); p = p / p.sum()
        if ok.sum() < 1 or t < DQ_WARM:
            return p
        w = p.copy()
        w[ok] = p[ok].sum() * dq_weights(p[ok], tau2pop[l], v[ok], dqcap)
        return w

    def tpop(l, seen, pk, Q, Vk):
        """DQ1d: heterogeneity of the population offsets = spread of the memory minus memory AND sample noise."""
        v = vk(l)[seen]; v = np.where(np.isfinite(v), v, 0.0)
        Vt_ = float(sum(p_ * (1 - p_) * (min(V_, 1e3) + v_) for p_, V_, v_ in zip(pk, Vk, v)))
        dd_ = 1 - float((pk ** 2).sum())
        return max((Q - Vt_) / dd_, 0.0) if dd_ > 1e-9 else 0.0

    rr = "-rr" in arm
    zt = "-tz" in arm
    rr_rng = np.random.default_rng([seed, 9917]); perm = [None] * K; ptr = [0] * K

    def rr_sampler(k):
        n = len(train[k][1]); out = []
        while len(out) < sm.BATCH:
            if perm[k] is None or ptr[k] >= n:
                perm[k] = rr_rng.permutation(n); ptr[k] = 0
            take = min(sm.BATCH - len(out), n - ptr[k])
            out.extend(perm[k][ptr[k]:ptr[k] + take]); ptr[k] += take
        return np.array(out)
    hist = {d: [] for d in DEPLOYS}
    for t in range(T):
        lr = lr0 / (1 + t / decay)
        corr = None
        if dfc:
            lae = lam if age is None else np.where(t - last <= age, lam, 0.0)
            if dq_gauge:                                             # DC gauge mean with the DQ target weights
                wg = [dqw(range(K), l) for l in range(L)]
                cbar = [sum(wg[l][j] * lae[j, l] * dh[j][l] for j in range(K)) for l in range(L)]
            else:
                cbar = [sum(pi[j] * lae[j, l] * dh[j][l] for j in range(K)) for l in range(L)]
            corr = [[-(lae[k, l] * dh[k][l] - cbar[l]) for l in range(L)] for k in range(K)]
        reps, zs, s2s, steps_k = {}, {}, {}, {}
        kobs, S_old = {}, [x.copy() for x in S]
        for k in range(K):
            if not present[t, k]:
                continue
            steps, low = sm.TAU[k], sm.LOWEST[k]
            if arm != "FedNova" and sm.LOWEST[k] > 0 and k not in h.MEMBOUND:
                steps, low = max(1, steps // 2), 0                   # COVER: s//2 full-depth steps
            if drop[t, k]:
                steps = int(frac[t, k] * steps)
                if steps == 0:
                    continue
            reps[k], zs[k], s2s[k] = local(core, S, k, steps, lr, train, rng, corr[k] if dfc else None, low,
                                           sampler=rr_sampler if rr else None)
            steps_k[k] = steps
        if dqm is not None:                                     # per-client s2 EWMA (-> v_k), COVER z-spread moments
            for k in reps:
                for l in s2s[k]:
                    s2bar[k, l] = s2s[k][l] if np.isnan(s2bar[k, l]) else \
                        DQ_EWMA * s2bar[k, l] + (1 - DQ_EWMA) * s2s[k][l]
            if not dfc or zt:
                for l in range(L):
                    ks = [k for k in reps if l in reps[k]]
                    if len(ks) < 2:
                        continue
                    p = np.array([pi[k] for k in ks]); p = p / p.sum()
                    zbar = sum(pk_ * zs[k][l] for pk_, k in zip(p, ks))
                    Qz = float(sum(pk_ * np.mean((zs[k][l] - zbar) ** 2) for pk_, k in zip(p, ks)))
                    nz = float(sum(pk_ * (1 - pk_) * (s2s[k][l] + vk(l)[k]) for pk_, k in zip(p, ks)))
                    dz = 1 - float((p ** 2).sum())
                    if zd[l] == 0:
                        zq[l], zn[l], zd[l] = Qz, nz, dz
                    else:
                        zq[l] = DQ_EWMA * zq[l] + (1 - DQ_EWMA) * Qz
                        zn[l] = DQ_EWMA * zn[l] + (1 - DQ_EWMA) * nz
                        zd[l] = DQ_EWMA * zd[l] + (1 - DQ_EWMA) * dz
                    tau2pop[l] = max((zq[l] - zn[l]) / zd[l], 0.0)
        for l in range(L):
            ks = [k for k in reps if l in reps[k]]
            if not ks:
                continue
            if baw:
                s2l = np.mean([s2s[k][l] for k in ks])
                prn = np.array([pi[k] for k in ks]); prn = prn / prn.sum()
                res = np.array([(1 - lam[k, l]) ** 2 * tau2[l] + lam[k, l] ** 2 * min(Vv[k, l], 1e3) for k in ks])
                rho2 = float(prn @ res)
                qk = np.array([s2l / (steps_k[k] * RH) for k in ks])
                dn = 1.0 / (rho2 + qk)
                half_nu = (1 - float((prn * rho2 * dn).sum())) / dn.sum()
                w = (prn * rho2 + half_nu) * dn
            elif dq_agg:
                w = dqw(ks, l)
                if dqm == "adapt" and dfc:
                    pa = np.array([pi[k] for k in ks]); pa = pa / pa.sum()
                    lb = float(sum(p_ * lam[k, l] for p_, k in zip(pa, ks)))
                    w = (1 - lb) * w + lb * pa
                if DIAG is not None:
                    DIAG.append(dict(kind="dq", t=t, l=l, ks=list(ks), w=np.round(w / w.sum(), 3), tau2pop=tau2pop[l],
                                     tau2=tau2[l], v=vk(l).copy(), lam=lam[:, l].copy(), V=Vv[:, l].copy()))
            else:
                w = np.array([pi[k] for k in ks])
            g = sum(wk * reps[k][l] for wk, k in zip(w, ks)) / w.sum()
            delta = -lr * tau_eff * g
            if plain_step:
                S[l] = S[l] + delta
            else:
                buf[l] = mom * buf[l] + delta
                S[l] = S[l] + slr * buf[l]
            if dfc and (kal is not None or mm is not None):        # Kalman memory: update after the full step
                kobs[l] = (ks, {k: zs[k][l] for k in ks}, np.mean([s2s[k][l] for k in ks]))
            if dfc and kal is None and mm is None:                 # offset memory, after the step (as in osim)
                s2l = np.mean([s2s[k][l] for k in ks])
                pr = np.array([pi[k] for k in ks])
                chat = sum(p * (zs[k][l] - dh[k][l]) for p, k in zip(pr, ks)) / pr.sum()
                for k in ks:
                    nn[k, l] += 1
                    last[k, l] = t
                    gain = max(1.0 / nn[k, l], gmin)
                    Vv[k, l] = s2l if nn[k, l] == 1 else (1 - gain) ** 2 * Vv[k, l] + gain ** 2 * s2l
                    dh[k][l] = dh[k][l] + gain * ((zs[k][l] - chat) - dh[k][l])
                seen = [k for k in range(K) if nn[k, l] > 0]
                pk = np.array([pi[k] for k in seen]); pk = pk / pk.sum()
                dbar = sum(p * dh[k][l] for p, k in zip(pk, seen))
                Q = float(sum(p * np.mean((dh[k][l] - dbar) ** 2) for p, k in zip(pk, seen)))
                Vt = float(sum(p * (1 - p) * min(Vv[k, l], 1e3) for p, k in zip(pk, seen)))
                dd = 1 - float((pk ** 2).sum())
                tau2[l] = max((Q - Vt) / dd, 0.0) if dd > 1e-9 else 0.0
                if dq_gauge and not zt:
                    tau2pop[l] = tpop(l, seen, pk, Q, [Vv[k, l] for k in seen])
                for k in seen:
                    lam[k, l] = tau2[l] / (tau2[l] + Vv[k, l])
                if DIAG is not None:
                    DIAG.append(dict(t=t, l=l, tau2=tau2[l], s2=s2l, lam=lam[:, l].copy(), V=Vv[:, l].copy(),
                                     w=dict(zip(ks, np.round(w / w.sum(), 3))), gnorm=float(np.sqrt(np.mean(g ** 2))),
                                     dhn=[float(np.sqrt(np.mean(dh[k][l] ** 2))) for k in range(K)]))
        if dfc and kal is not None:
            Mt = sum(float(((S[l] - S_old[l]) ** 2).sum()) for l in range(L)) / sum(x.size for x in S)
            for l in range(L):
                if l in kobs and len(kobs[l][0]) >= 2:         # a lone reporter's e_k = dh_k: no information
                    ks, zl, s2l = kobs[l]
                    s2last[l] = s2l
                    pr = np.array([pi[k] for k in ks]); pn = pr / pr.sum()
                    chat = sum(p * (zl[k] - dh[k][l]) for p, k in zip(pn, ks))
                    sp2 = float((pn ** 2).sum())
                    for p, k in zip(pn, ks):
                        e = zl[k] - chat
                        Robs = s2l * (1 - 2 * p + sp2)              # noise variance of z_k - chat
                        if kada and e_prev[k][l] is not None:       # consecutive-report difference -> kappa
                            kap_num[l] = KRHO * kap_num[l] + float(np.mean((e - e_prev[k][l]) ** 2)) \
                                - (Robs + r_prev[k, l])
                            kap_den[l] = KRHO * kap_den[l] + (Mcum - m_prev[k, l])
                            kap[l] = max(kap_num[l] / kap_den[l], 0.0) if kap_den[l] > 0 else 0.0
                        if kada:
                            e_prev[k][l], r_prev[k, l], m_prev[k, l] = e.copy(), Robs, Mcum
                        nn[k, l] += 1
                        last[k, l] = t
                        if nn[k, l] == 1:                           # flat prior: first report taken as is
                            gain, Vpost = 1.0, Robs
                        else:                                       # Vv holds the predicted variance P^-
                            gain = Vv[k, l] / max(Vv[k, l] + Robs, 1e-300); Vpost = (1 - gain) * Vv[k, l]
                        dh[k][l] = dh[k][l] + gain * (e - dh[k][l])
                        Vv[k, l] = Vpost
                seen = [k for k in range(K) if nn[k, l] > 0]
                if not seen:
                    continue
                q = kap[l] * Mt if kada else kr * s2last[l]
                # tau2 = spread of the offsets at theta_t: use the error variance w.r.t. delta_t (before prediction)
                pk = np.array([pi[k] for k in seen]); pk = pk / pk.sum()
                dbar = sum(p * dh[k][l] for p, k in zip(pk, seen))
                Q = float(sum(p * np.mean((dh[k][l] - dbar) ** 2) for p, k in zip(pk, seen)))
                Vt = float(sum(p * (1 - p) * min(Vv[k, l], 1e3) for p, k in zip(pk, seen)))
                dd = 1 - float((pk ** 2).sum())
                tau2[l] = max((Q - Vt) / dd, 0.0) if dd > 1e-9 else 0.0
                if dq_gauge and not zt:
                    tau2pop[l] = tpop(l, seen, pk, Q, [Vv[k, l] for k in seen])
                for k in seen:                                      # predict to theta_{t+1}: absent clients age
                    Vv[k, l] += q
                    lam[k, l] = tau2[l] / (tau2[l] + Vv[k, l])      # shrinkage at the point of use
                if DIAG is not None:
                    DIAG.append(dict(t=t, l=l, tau2=tau2[l], q=q, kap=kap[l], Mt=Mt, lam=lam[:, l].copy(),
                                     V=Vv[:, l].copy(), dhn=[float(np.sqrt(np.mean(dh[k][l] ** 2))) for k in range(K)]))
            Mcum += Mt
        if dfc and mm is not None:                                 # multiple-model (MMAE) memory, 09 §8b
            for l in range(L):
                if l in kobs and len(kobs[l][0]) >= 2:
                    ks, zl, s2l = kobs[l]
                    s2last[l] = s2l
                    pr = np.array([pi[k] for k in ks]); pn = pr / pr.sum()
                    sp2 = float((pn ** 2).sum())
                    first = {k: nn[k, l] == 0 for k in ks}
                    ll = np.zeros(len(QM))
                    for m in range(len(QM)):
                        chat = sum(p * (zl[k] - dhM[m][k][l]) for p, k in zip(pn, ks))
                        for p, k in zip(pn, ks):
                            e = zl[k] - chat
                            Robs = s2l * (1 - 2 * p + sp2)
                            if first[k]:
                                dhM[m][k][l] = e.copy(); VM[m, k, l] = Robs
                                continue
                            Sp = VM[m, k, l] + Robs                 # innovation variance (per coordinate)
                            nu = e - dhM[m][k][l]
                            ll[m] += -0.5 * float(nu.size * np.log(Sp) + (nu ** 2).sum() / Sp)
                            gain = VM[m, k, l] / max(Sp, 1e-300)
                            dhM[m][k][l] = dhM[m][k][l] + gain * nu
                            VM[m, k, l] = (1 - gain) * VM[m, k, l]
                    for k in ks:
                        nn[k, l] += 1
                        last[k, l] = t
                    lg = logmu[l] + ll
                    mu = np.exp(lg - lg.max()); mu = mu / mu.sum()
                    mu = (1 - MEPS) * mu + MEPS / len(QM)          # switching floor (IMM-style mixing)
                    logmu[l] = np.log(mu)
                seen = [k for k in range(K) if nn[k, l] > 0]
                if not seen:
                    continue
                mu = np.exp(logmu[l])
                spr = {}
                for k in seen:                                      # moment-matched combination
                    dh[k][l] = sum(mu[m] * dhM[m][k][l] for m in range(len(QM)))
                    spr[k] = [float(np.mean((dhM[m][k][l] - dh[k][l]) ** 2)) for m in range(len(QM))]
                Vpre = {k: sum(mu[m] * (VM[m, k, l] + spr[k][m]) for m in range(len(QM))) for k in seen}
                pk = np.array([pi[k] for k in seen]); pk = pk / pk.sum()
                dbar = sum(p * dh[k][l] for p, k in zip(pk, seen))
                Q = float(sum(p * np.mean((dh[k][l] - dbar) ** 2) for p, k in zip(pk, seen)))
                Vt = float(sum(p * (1 - p) * min(Vpre[k], 1e3) for p, k in zip(pk, seen)))
                dd = 1 - float((pk ** 2).sum())
                tau2[l] = max((Q - Vt) / dd, 0.0) if dd > 1e-9 else 0.0
                if dq_gauge and not zt:
                    tau2pop[l] = tpop(l, seen, pk, Q, [Vpre[k] for k in seen])
                for k in seen:                                      # each model predicts; absent clients age
                    for m in range(len(QM)):
                        VM[m, k, l] += QM[m] * s2last[l]
                    Vv[k, l] = sum(mu[m] * (VM[m, k, l] + spr[k][m]) for m in range(len(QM)))
                    lam[k, l] = tau2[l] / (tau2[l] + Vv[k, l])
                if DIAG is not None:
                    DIAG.append(dict(t=t, l=l, mu=mu.copy(), tau2=tau2[l], lam=lam[:, l].copy(), V=Vv[:, l].copy()))
        es = lr0 / (1 + (t + 1) / decay) * (t + 2) ** 2              # PP2 weight of S_{t+1}
        num = [num[l] + es * S[l] for l in range(L)]; den += es
        if t % eval_every == eval_every - 1:
            for d, SS in (("plain", S), ("PP2", [num[l] / den for l in range(L)])):
                Ws = core.weights(SS)
                hist[d].append((t, [sm.accuracy(Ws, *test[k]) for k in range(K)],
                                [sm.xent(Ws, *test[k]) for k in range(K)]))
    out = {}
    for d in DEPLOYS:
        acc = np.array([x[1] for x in hist[d]]); xs = np.array([x[2] for x in hist[d]])
        if not np.all(np.isfinite(xs[-4:])):
            out[d] = None
            continue
        pc = acc[-4:].mean(0)
        out[d] = dict(pc=pc.tolist(), mean=float(pc.mean()), worst=float(pc.min()), mixt=float(pc @ sm.N_FRAC),
                      xent=float(xs[-4:].mean()), c4=float(pc[4]), c4x=float(xs[-4:, 4].mean()))
    return out


def _job(a):
    try:
        with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            return a, run(*a)
    except (FloatingPointError, np.linalg.LinAlgError, ValueError):
        return a, {d: None for d in DEPLOYS}


def main(seed0, nseeds, out, worlds, procs=None):
    tune = [(w, a, sd, hp) for w in worlds for a in ARMS for hp in GRID for sd in h.TUNE_SEEDS]
    sc = {}
    with Pool(procs or os.cpu_count()) as pool:
        for (w, a, sd, hp), r in pool.imap_unordered(_job, tune):
            for d in DEPLOYS:
                sc.setdefault((w, a, d, hp), []).append(np.inf if r[d] is None else r[d]["xent"])
        best = {}
        for w in worlds:
            for a in ARMS:
                for d in DEPLOYS:
                    s = {hp: float(np.mean(sc[(w, a, d, hp)])) for hp in GRID}
                    best[(w, a, d)] = min(s, key=s.get)
                    print(f"tune {w:4s} {a:8s} {d:5s} -> {best[(w, a, d)]}  xent {s[best[(w, a, d)]]:.4f}", flush=True)
        ev = sorted({(w, a, seed0 + i, best[(w, a, d)]) for w in worlds for a in ARMS for d in DEPLOYS
                     for i in range(nseeds)})
        res = {}
        for (w, a, sd, hp), r in pool.imap_unordered(_job, ev):
            res[(w, a, sd, hp)] = r
    runs = []
    for w in worlds:
        for a in ARMS:
            for d in DEPLOYS:
                for i in range(nseeds):
                    r = res[(w, a, seed0 + i, best[(w, a, d)])][d]
                    runs.append(dict(world=w, arm=a, deploy=d, seed=seed0 + i, **(r or {})))
    json.dump({"best": {f"{w}|{a}|{d}": list(hp) for (w, a, d), hp in best.items()}, "runs": runs},
              open(out, "w"))
    report(runs, worlds, nseeds)


def report(runs, worlds, nseeds):
    get = {(r["world"], r["arm"], r["deploy"], r["seed"]): r for r in runs}
    seeds = sorted({r["seed"] for r in runs})
    for w in worlds:
        print(f"\n=== {w}: {nseeds} paired seeds; xent (= F_pi, lower better), mean/worst acc; diffs vs COVER plain ===")
        for a in ARMS:
            for d in DEPLOYS:
                R = [get[(w, a, d, s)] for s in seeds if "xent" in get[(w, a, d, s)]]
                ref = [get[(w, "COVER", "plain", s)] for s in seeds]
                if not R:
                    print(f"  {a:8s} {d:5s} all diverged"); continue
                dx = [get[(w, a, d, s)]["xent"] - get[(w, "COVER", "plain", s)]["xent"] for s in seeds
                      if "xent" in get[(w, a, d, s)] and "xent" in get[(w, "COVER", "plain", s)]]
                dw = [get[(w, a, d, s)]["worst"] - get[(w, "COVER", "plain", s)]["worst"] for s in seeds
                      if "xent" in get[(w, a, d, s)] and "xent" in get[(w, "COVER", "plain", s)]]
                print(f"  {a:8s} {d:5s} xent {np.mean([r['xent'] for r in R]):.4f}  mean {np.mean([r['mean'] for r in R]):.4f}"
                      f"  worst {np.mean([r['worst'] for r in R]):.4f}  | dxent {np.mean(dx):+.4f}±{np.std(dx):.4f}"
                      f" ({sum(x < 0 for x in dx)}/{len(dx)})  dworst {np.mean(dw):+.4f} ({sum(x > 0 for x in dw)}/{len(dw)})"
                      + (f"  [{nseeds - len(R)} diverged]" if len(R) < nseeds else ""), flush=True)
        _ = ref


if __name__ == "__main__":
    s0, ns, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    worlds = sys.argv[4:] or ["S2", "REV", "S1", "O", "L"]
    if os.environ.get("ARMS"):
        ARMS[:] = os.environ["ARMS"].split(",")
    main(s0, ns, out, worlds, procs=int(os.environ.get("PROCS", "0")) or None)
