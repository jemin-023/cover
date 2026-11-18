"""Independent M0 simulator for the COVER proof swarm (falsifier).  numpy only; run with swarm/venv/bin/python.

Model M0: K clients, L blocks of dimension d (P = L*d), F_k(th) = 1/2 (th - th_k)^T H_k (th - th_k), H_k PSD with
adjustable cross-block coupling, F_pi = sum_k pi_k F_k.  Stochastic gradient g = H_k (th - th_k) + xi, xi iid per
step, per-coordinate variance sigma_k^2 (Gaussian or Student-t scaled to the same variance).

Algorithm (mirrors code/lm/fedlora.py `run`/`alloc`/`local`/`clip_reports`, see swarm/ALGO_AS_CODED.md):
  per round t, per seed (vectorised over S seeds):
   1. presence ~ Bern(p_k); allocation -> steps a_k and lowest trained block (pluggable `alloc`); a_k = 0 -> skip;
      crash w.p. q_k: a_k <- floor(f a_k), f ~ U(0,1); skip if 0.
   2. local plain SGD from th_t at lr_t = lr0/(1+t/decay) (decay=None: constant) on blocks >= lowest.
   3. report y_{k,l} = -(raw delta)/(lr_t * a_k)  (path-average stochastic gradient), per trained block.
   4. per block: reporters R_l, optional clip (pluggable `clip`), aggregate (pluggable `aggregate`, default
      FedNova-uniform: g_l = tau_eff * sum_{k in R_l} pi_k/pi(R_l) * ytilde_{k,l}, tau_eff = sum_k pi_k s_k).
   5. heavy ball per block, only on blocks with >=1 reporter (as coded):  m <- beta m - lr_t g ; th <- th + eta_s m.
Two local engines: "step" (explicit SGD loop: any noise, any lr schedule, multi-phase local programs) and "exact"
(Gaussian noise + constant lr: the local run is sampled exactly from its closed-form Gaussian law; ~10x faster).
See README_m0_sim.md for the API.  Seeds: use >= 1000 (0-102 burned).
"""
import argparse
import itertools
import time
from dataclasses import dataclass, field

import numpy as np

# ------------------------------------------------------------------ GPT-2 constants (fedlora.py @ a4d4cbc)
GPT2 = dict(K=5, s=np.array([40, 20, 10, 4, 2]), p=np.array([1.0, 0.9, 0.8, 0.6, 0.5]),
            q=np.array([0.0, 0.05, 0.1, 0.3, 0.3]), pi=np.full(5, 0.2), L=12, top_k=2,
            weak=np.array([False, False, False, True, True]), rho=0.7035458360522266)   # C_RATIO = C_RATIO_MACS


# ------------------------------------------------------------------ world
@dataclass
class World:
    H: np.ndarray            # (K,P,P) symmetric PSD
    th: np.ndarray           # (K,P) client minimisers
    L: int
    d: int
    pi: np.ndarray           # (K,)
    s: np.ndarray            # (K,) int step budgets
    p: np.ndarray            # (K,) availability
    q: np.ndarray            # (K,) crash prob
    lowest: np.ndarray       # (K,) lowest block a weak client reaches under top-only (0 = strong)
    sigma: np.ndarray        # (K,) per-coordinate gradient-noise std
    noise: str = "gauss"     # "gauss" | "t<nu>" e.g. "t3"
    meta: dict = field(default_factory=dict)

    @property
    def K(self):
        return len(self.pi)

    @property
    def P(self):
        return self.L * self.d

    @property
    def tau_eff(self):
        return float(self.pi @ self.s)

    def Hpi(self):
        return np.einsum("k,kpq->pq", self.pi, self.H)

    def opt(self):
        """argmin F_pi and F_pi* (least-squares if Hpi singular)."""
        Hp = self.Hpi()
        b = np.einsum("k,kpq,kq->p", self.pi, self.H, self.th)
        ts = np.linalg.lstsq(Hp, b, rcond=None)[0]
        return ts, float(self.F(ts[None])[0])

    def F(self, TH):
        """F_pi at rows of TH (...,P)."""
        E = TH[..., None, :] - self.th                          # (...,K,P)
        return 0.5 * np.einsum("k,...kp,kpq,...kq->...", self.pi, E, self.H, E)


def _rand_spd(rng, n, lam):
    Q = np.linalg.qr(rng.standard_normal((n, n)))[0]
    return (Q * rng.uniform(lam[0], lam[1], n)) @ Q.T


def make_world(seed=1000, K=5, L=12, d=2, lam=(0.2, 1.0), gamma=0.3, h_het=0.0, tau_top=1.0, tau_low=1.0,
               r_low=None, top_k=2, s=None, p=None, q=None, pi=None, weak=None, sigma=0.5, noise="gauss",
               center=True):
    """Random M0 world.  gamma in [0,1]: cross-block coupling (0 = block-diagonal H).  h_het: Hessian heterogeneity
    (H_k = (1-h) H_common + h H_k').  Offsets th_k - mean: per-coordinate std tau_top on the top `top_k` blocks,
    tau_low on the others.  r_low: if given, lower offsets = sqrt(1-r) * (fixed linear map of the top offsets,
    normalised) + sqrt(r) * fresh noise, so a linear predictor from top to lower offsets has residual fraction ~ r.
    Defaults: GPT-2 participation/step constants."""
    rng = np.random.default_rng([seed, 11])
    s = GPT2["s"] if s is None else np.asarray(s)
    p = GPT2["p"] if p is None else np.asarray(p, float)
    q = GPT2["q"] if q is None else np.asarray(q, float)
    pi = np.full(K, 1 / K) if pi is None else np.asarray(pi, float)
    weak = GPT2["weak"] if weak is None else np.asarray(weak, bool)
    P = L * d

    def one():
        Hb = np.zeros((P, P))
        for l in range(L):
            Hb[l * d:(l + 1) * d, l * d:(l + 1) * d] = _rand_spd(rng, d, lam)
        return (1 - gamma) * Hb + gamma * _rand_spd(rng, P, lam)

    Hc = one()
    H = np.stack([(1 - h_het) * Hc + h_het * one() for _ in range(K)])
    H = 0.5 * (H + H.transpose(0, 2, 1))
    ntop = top_k * d
    top = rng.standard_normal((K, ntop)) * tau_top
    if r_low is None:
        low = rng.standard_normal((K, P - ntop)) * tau_low
    else:
        M = rng.standard_normal((ntop, P - ntop))
        pred = top @ M
        pred = pred / pred.std() if pred.std() > 0 else pred
        low = tau_low * (np.sqrt(1 - r_low) * pred + np.sqrt(r_low) * rng.standard_normal((K, P - ntop)))
    off = np.concatenate([low, top], 1)
    if center:
        off = off - pi @ off
    th = rng.standard_normal(P) * 0.0 + off
    lowest = np.where(weak, L - top_k, 0)
    sig = np.broadcast_to(np.asarray(sigma, float), (K,)).copy()
    return World(H=H, th=th, L=L, d=d, pi=pi, s=s.astype(int), p=p, q=q, lowest=lowest, sigma=sig, noise=noise,
                 meta=dict(seed=seed, lam=lam, gamma=gamma, h_het=h_het, tau_top=tau_top, tau_low=tau_low,
                           r_low=r_low))


# ------------------------------------------------------------------ pluggable pieces
# alloc(world, arm_rho, U, t) -> (a (S,K) int, low (S,K) int)   [before presence/crash]
#   or -> list of phases [(a1, low1), (a2, low2), ...]  (step engine only): run a1 steps on blocks>=low1, then ...
def alloc_cover(w, rho, U, t):
    S = U.shape[0]
    a = np.broadcast_to(w.s, (S, w.K)).copy()
    weak = w.lowest > 0
    a[:, weak] = np.floor(rho * w.s[weak] + U[:, weak]).astype(int)
    return a, np.zeros((S, w.K), int)


def alloc_topfednova(w, rho, U, t):
    S = U.shape[0]
    return np.broadcast_to(w.s, (S, w.K)).copy(), np.broadcast_to(w.lowest, (S, w.K)).copy()


def alloc_topsame(w, rho, U, t):
    a, _ = alloc_cover(w, rho, U, t)
    return a, np.broadcast_to(w.lowest, (U.shape[0], w.K)).copy()


def alloc_fullsame(w, rho, U, t):             # oracle: weak clients run s full-depth steps (not equal compute)
    S = U.shape[0]
    return np.broadcast_to(w.s, (S, w.K)).copy(), np.zeros((S, w.K), int)


ALLOCS = {"COVER": alloc_cover, "FedNova": alloc_topfednova, "top-same": alloc_topsame, "full-same": alloc_fullsame}


# clip(y (S,K,L,d), R (S,K,L) bool, ctx) -> ytilde ;  ctx["stats"] collects binding counts
def clip_none(y, R, ctx):
    return y


def make_clip_median(c=2.0):
    def clip_median(y, R, ctx):
        n = np.sqrt((y ** 2).sum(-1))                          # (S,K,L)
        with np.errstate(all="ignore"):
            med = np.nanmedian(np.where(R, n, np.nan), axis=1)  # (S,L); numpy median of reporters
        cap = c * med
        fac = np.where(R, np.minimum(1.0, cap[:, None, :] / np.maximum(n, 1e-30)), 1.0)
        fac = np.nan_to_num(fac, nan=1.0)
        st = ctx["stats"]
        nR = R.sum(1)                                          # (S,L)
        bind = (fac < 1) & R
        for m in range(1, R.shape[1] + 1):
            sel = nR == m
            st.setdefault(f"clip_blocks_R{m}", 0)
            st[f"clip_blocks_R{m}"] += int(sel.sum())
            st.setdefault(f"clip_bind_R{m}", 0)
            st[f"clip_bind_R{m}"] += int((bind.any(1) & sel).sum())
        return y * fac[..., None]
    clip_median.c = c
    return clip_median


# aggregate(ytilde (S,K,L,d), R (S,K,L), counts (S,K,L) steps that touched block, ctx) -> (g (S,L,d), has (S,L))
def agg_fednova_uniform(y, R, counts, ctx):
    w = ctx["world"]
    wt = w.pi[None, :, None] * R                               # (S,K,L)
    den = wt.sum(1)                                            # (S,L)
    has = den > 0
    wt = wt / np.where(has, den, 1.0)[:, None, :]
    g = w.tau_eff * np.einsum("skl,skld->sld", wt, y)
    return g, has


# ------------------------------------------------------------------ algorithm config
@dataclass
class Algo:
    arm: str = "COVER"                  # name; selects default alloc if alloc is None
    rho: float = GPT2["rho"]
    eta_s: float = 1.0
    beta: float = 0.0
    lr0: float = 0.02
    decay: float = None                 # None: constant local lr; fedlora uses 20 (with T=40)
    clip: object = None                 # None | float c | callable
    alloc: object = None                # callable or None
    aggregate: object = None            # callable or None

    def fns(self):
        al = self.alloc or ALLOCS[self.arm.removesuffix("-clip")]
        c = self.clip
        if c is None and self.arm.endswith("-clip"):
            c = 2.0
        cl = clip_none if c is None else (make_clip_median(c) if np.isscalar(c) else c)
        ag = self.aggregate or agg_fednova_uniform
        return al, cl, ag


# ------------------------------------------------------------------ exact local engine tables
class ExactTables:
    """For constant lr and Gaussian noise: per (k, low, a): Gm with y = Gm (th0 - th_k) + Sm z, z ~ N(0, I_P)."""

    def __init__(self, w, lr, amax):
        K, P, d, L = w.K, w.P, w.d, w.L
        self.Gm = np.zeros((K, L, amax + 1, P, P))
        self.Sm = np.zeros((K, L, amax + 1, P, P))
        sig2 = _sigKP(w) ** 2
        for k in range(K):
            Dk = np.diag(sig2[k])
            for low in range(L):
                Pm = np.diag((np.arange(P) >= low * d).astype(float))
                A = np.eye(P) - lr * Pm @ w.H[k]
                Ai = np.eye(P)
                sumA = np.zeros((P, P))
                cov = np.zeros((P, P))
                for a in range(1, amax + 1):
                    sumA += Ai
                    cov += Ai @ Pm @ Dk @ Pm @ Ai.T
                    Ai = A @ Ai
                    self.Gm[k, low, a] = sumA @ Pm @ w.H[k] / a
                    C = cov / a ** 2
                    ev, V = np.linalg.eigh(0.5 * (C + C.T))
                    self.Sm[k, low, a] = V * np.sqrt(np.maximum(ev, 0))


# ------------------------------------------------------------------ simulator
def _sigKP(w):
    """per-client per-coordinate noise std (K,P); w.sigma may be (K,) or (K,P)."""
    return w.sigma if np.ndim(w.sigma) == 2 else np.repeat(np.asarray(w.sigma)[:, None], w.P, 1)


def _noise(rng, shape, kind):
    if kind == "gauss":
        return rng.standard_normal(shape)
    nu = float(kind[1:])
    assert nu > 2, "t noise needs nu > 2 for finite variance"
    return rng.standard_t(nu, shape) * np.sqrt((nu - 2) / nu)


def simulate(w, algo, T=1000, S=100, seed=1000, engine="auto", th0=None, rec_every=10, burn=0.5, blow=1e6,
             part_seed=None, keep_traj=True, verbose=False):
    """Run S independent seeds of `algo` on world `w` for T rounds.  part_seed: seed of the participation/crash/
    rounding stream (default = seed); share it across arms for paired comparisons.  Returns a dict:
      traj (n_rec,S) excess F_pi - F*, rec_t, blown (S,) bool, blow_t (S,) round of blow-up (-1 none),
      stat_mean (P,) and stat_cov (P,P) of th over rounds >= burn*T and non-blown seeds, stat_excess (mean excess),
      excess_final (S,), th_final (S,P), stats (clip-binding counters, steps run), secs."""
    t0 = time.time()
    alloc, clip, agg = algo.fns()
    K, L, d, P = w.K, w.L, w.d, w.P
    rng_part = np.random.default_rng([seed if part_seed is None else part_seed, 1])
    rng_noise = np.random.default_rng([seed, 2])
    ts, Fs = w.opt()
    th = np.zeros((S, P)) if th0 is None else np.broadcast_to(th0, (S, P)).copy()
    m = np.zeros((S, P))
    tau_eff = w.tau_eff
    if engine == "auto":
        engine = "exact" if (algo.decay is None and w.noise == "gauss") else "step"
    tables = None
    amax = int(w.s.max())
    if engine == "exact":
        assert algo.decay is None and w.noise == "gauss"
        tables = ExactTables(w, algo.lr0, amax)
    blown = np.zeros(S, bool)
    blow_t = np.full(S, -1)
    traj, rec_t = [], []
    acc_n, acc_s1, acc_s2, acc_ex = 0, np.zeros(P), np.zeros((P, P)), 0.0
    stats = {"steps": np.zeros(K)}
    ctx = dict(world=w, algo=algo, stats=stats)
    blk = np.arange(P) // d                                   # coordinate -> block
    for t in range(T):
        lr = algo.lr0 if algo.decay is None else algo.lr0 / (1 + t / algo.decay)
        rp = rng_part.random((4, S, K))
        present, drop, frac, U = rp[0] < w.p, rp[1] < w.q, rp[2], rp[3]
        ctx["t"], ctx["lr"] = t, lr
        out = alloc(w, algo.rho, U, t)
        phases = out if isinstance(out, list) else [out]
        tot = sum(ph[0] for ph in phases)
        tot = np.where(present, tot, 0)
        crash = drop & (tot > 0)
        newtot = np.where(crash, np.floor(frac * tot).astype(int), tot)
        # truncate phases in order to the crashed total (a crash stops the local run)
        rem = newtot.copy()
        phs = []
        for a_ph, low_ph in phases:
            take = np.minimum(np.where(present, a_ph, 0), rem)
            rem = rem - take
            phs.append((take, low_ph))
        a = newtot                                            # (S,K) steps actually run
        stats["steps"] += a.sum(0)
        rep = a > 0
        ctx["a"], ctx["present"] = a, present
        # ---- local training -> raw delta (S,K,P) and per-block step counts (S,K,L)
        counts = np.zeros((S, K, L), int)
        for take, low_ph in phs:
            counts += take[..., None] * (np.arange(L)[None, None, :] >= low_ph[..., None])
        if engine == "exact":
            assert len(phs) == 1, "exact engine supports single-phase allocations only"
            take, low_ph = phs[0]
            kk = np.broadcast_to(np.arange(K), (S, K))
            Gm = tables.Gm[kk, low_ph, take]                  # (S,K,P,P)
            Sm = tables.Sm[kk, low_ph, take]
            E0 = th[:, None, :] - w.th[None]
            z = rng_noise.standard_normal((S, K, P))
            y_full = np.einsum("skpq,skq->skp", Gm, E0) + np.einsum("skpq,skq->skp", Sm, z)
            raw = -lr * a[..., None] * y_full
        elif engine == "lin":
            # model M0-lin (prover-3 A7): report = start-point gradient on trained coords + mean of a iid noises
            assert len(phs) == 1, "lin engine supports single-phase allocations only"
            take, low_ph = phs[0]
            mask = (blk[None, None, :] >= low_ph[..., None]).astype(float)
            E0 = th[:, None, :] - w.th[None]
            z = _noise(rng_noise, (S, K, P), w.noise)
            y_full = mask * (np.einsum("kpq,skq->skp", w.H, E0)
                             + z * _sigKP(w)[None] / np.sqrt(np.maximum(take, 1))[..., None])
            raw = -lr * a[..., None] * y_full
        else:
            loc = np.repeat(th[:, None, :], K, 1)
            for take, low_ph in phs:
                mask = (blk[None, None, :] >= low_ph[..., None]).astype(float)   # (S,K,P)
                nmax = int(take.max()) if take.size else 0
                for j in range(nmax):
                    act = (j < take)[..., None] * mask
                    g = np.einsum("kpq,skq->skp", w.H, loc - w.th[None])
                    g += _noise(rng_noise, (S, K, P), w.noise) * _sigKP(w)[None]
                    loc -= lr * act * g
            raw = loc - th[:, None, :]
        # ---- reports: y = -raw/(lr * steps that touched the block)
        R = rep[..., None] & (counts > 0)                     # (S,K,L)
        raw_b = raw.reshape(S, K, L, d)
        y = np.where(R[..., None], -raw_b / (lr * np.maximum(counts, 1))[..., None], 0.0)
        ctx["raw"], ctx["counts"] = raw_b, counts
        yt = clip(y, R, ctx)
        g, has = agg(yt, R, counts, ctx)                      # (S,L,d), (S,L)
        hasP = np.repeat(has, d, axis=1)                      # (S,P)
        gP = g.reshape(S, P)
        m = np.where(hasP, algo.beta * m - lr * gP, m)
        th = np.where(hasP, th + algo.eta_s * m, th)
        # ---- blow-up detection
        bad = ~np.isfinite(th).all(1) | (np.abs(th - ts).max(1) > blow)
        newb = bad & ~blown
        blow_t[newb] = t
        blown |= bad
        th[blown] = ts
        m[blown] = 0
        if keep_traj and (t % rec_every == 0 or t == T - 1):
            ex = w.F(th) - Fs
            ex[blown] = np.nan
            traj.append(ex)
            rec_t.append(t)
        if t >= burn * T:
            ok = ~blown
            X = th[ok]
            acc_n += len(X)
            acc_s1 += X.sum(0)
            acc_s2 += X.T @ X
            acc_ex += float((w.F(X) - Fs).sum())
    mu = acc_s1 / max(acc_n, 1)
    cov = acc_s2 / max(acc_n, 1) - np.outer(mu, mu)
    exf = w.F(th) - Fs
    exf[blown] = np.nan
    res = dict(traj=np.array(traj), rec_t=np.array(rec_t), blown=blown, blow_t=blow_t, stat_mean=mu, stat_cov=cov,
               stat_excess=acc_ex / acc_n if acc_n else float("nan"), excess_final=exf, th_final=th, stats=stats, theta_star=ts,
               F_star=Fs, engine=engine, secs=time.time() - t0)
    if verbose:
        print(summary(res))
    return res


def summary(res):
    bl = res["blown"].mean()
    return (f"engine={res['engine']} stat_excess={res['stat_excess']:.4e} final_excess_med="
            f"{np.nanmedian(res['excess_final']):.4e} blowups={bl:.3f} secs={res['secs']:.1f}")


# ------------------------------------------------------------------ mean dynamics (no clip): exact enumeration
def step_dist(w, k, arm_low_steps):
    """P(a_k = a) for a = 0..s_k, including presence and crash; arm_low_steps = 'eq' (stochastic rounding) or 'full'."""
    s = int(w.s[k])
    base = np.zeros(s + 1)
    if arm_low_steps == "full":
        base[s] = 1.0
    else:
        rs = arm_low_steps                                       # numeric rho
        lo = int(np.floor(rs * s))
        fr = rs * s - lo
        base[lo] += 1 - fr
        if fr > 0:
            base[lo + 1] += fr
    out = np.zeros(s + 1)
    for b, pb in enumerate(base):
        if pb == 0:
            continue
        out[b] += pb * (1 - w.q[k])
        if b > 0:
            out[:b] += pb * w.q[k] / b                          # floor(f b) uniform on 0..b-1
        else:
            out[0] += pb * w.q[k]
    pres = w.p[k] * out
    pres[0] += 1 - w.p[k]
    return pres


ARM_SPEC = {"COVER": ("rho", "all"), "FedNova": ("full", "top"), "top-same": ("rho", "top"),
            "full-same": ("full", "all")}


def mean_fixed_point(w, arm="COVER", rho=GPT2["rho"], lr=0.02):
    """Exact fixed point of the mean dynamics (constant lr, no clip, default FedNova-uniform aggregation).
    E[g(th)] = sum_k B_k (th - th_k);  th_bar = (sum B_k)^-1 sum B_k th_k.  Returns th_bar, B (K,P,P)."""
    K, L, d, P = w.K, w.L, w.d, w.P
    stp, reach = ARM_SPEC[arm]
    B = np.zeros((K, P, P))
    dists, lows = [], []
    for k in range(K):
        weak = w.lowest[k] > 0
        mode = rho if (weak and stp == "rho") else "full"
        dists.append(step_dist(w, k, mode))
        lows.append(w.lowest[k] if (weak and reach == "top") else 0)
    prep = np.array([1 - dd[0] for dd in dists])
    for k in range(K):
        low = lows[k]
        Pm = np.diag((np.arange(P) >= low * d).astype(float))
        A = np.eye(P) - lr * Pm @ w.H[k]
        Gs, Ai, sumA = {}, np.eye(P), np.zeros((P, P))
        EG = np.zeros((P, P))
        for a in range(1, len(dists[k])):
            sumA += Ai
            Ai = A @ Ai
            EG += dists[k][a] * (sumA @ Pm @ w.H[k] / a)
        # E[w_k | k reports block l] by enumeration of other clients' report indicators
        for l in range(L):
            if l < low:
                continue
            others = [j for j in range(K) if j != k and l >= lows[j]]
            ew = 0.0
            for bits in itertools.product([0, 1], repeat=len(others)):
                pr = np.prod([prep[j] if b else 1 - prep[j] for j, b in zip(others, bits)])
                den = w.pi[k] + sum(w.pi[j] for j, b in zip(others, bits) if b)
                ew += pr * w.pi[k] / den
            rows = slice(l * d, (l + 1) * d)
            B[k, rows] = w.tau_eff * ew * EG[rows]
        # (B_k already includes P(report) via EG weights summing to P(a>0))
    Bs = B.sum(0)
    rhs = np.einsum("kpq,kq->p", B, w.th)
    thb = np.linalg.lstsq(Bs, rhs, rcond=None)[0]
    return thb, B


def mean_map_mc(w, algo, n=20000, seed=1000):
    """Generic Monte-Carlo estimate of the affine mean one-round map th -> E[th_1 | th_0 = th] (sigma forced 0,
    beta must be 0) for ANY pluggable linear method, by common random numbers at th = 0 and th = e_i.
    Returns (M, b, fixed_point)."""
    import copy
    assert algo.beta == 0.0
    w0 = copy.copy(w)
    w0.sigma = np.zeros(w.K)
    P = w.P
    base = simulate(w0, algo, T=1, S=n, seed=seed, th0=np.zeros(P), keep_traj=False, burn=2)["th_final"].mean(0)
    M = np.zeros((P, P))
    for i in range(P):
        e = np.zeros(P)
        e[i] = 1.0
        M[:, i] = simulate(w0, algo, T=1, S=n, seed=seed, th0=e, keep_traj=False, burn=2)["th_final"].mean(0) - base
    fp = np.linalg.solve(np.eye(P) - M, base)
    return M, base, fp


# ------------------------------------------------------------------ self-tests
def selftest(verbose=True):
    ok = True

    def chk(name, cond, info=""):
        nonlocal ok
        ok &= bool(cond)
        if verbose:
            print(f"[{'PASS' if cond else 'FAIL'}] {name} {info}")

    # 1. K=1, full participation, no noise, s=1 -> exactly gradient descent with step lr*eta_s (beta=0)
    w = make_world(seed=1001, K=1, L=3, d=2, s=[1], p=[1.0], q=[0.0], pi=[1.0], weak=[False], sigma=0.0)
    w.th = np.array([[1.0, -2, 0.5, 3, -1, 2]])
    lr = 0.1
    for eng in ("step", "exact"):
        r = simulate(w, Algo(arm="COVER", lr0=lr), T=50, S=3, engine=eng, keep_traj=False)
        th = np.zeros(6)
        for _ in range(50):
            th = th - lr * w.H[0] @ (th - w.th[0])
        chk(f"K=1 s=1 == GD ({eng})", np.abs(r["th_final"] - th).max() < 1e-12, f"err={np.abs(r['th_final']-th).max():.1e}")
    # 1b. K=1, s=5: tau_eff=5, one round = 5 local steps averaged -> server move = raw delta (lr cancels) exactly
    w.s = np.array([5])
    r = simulate(w, Algo(arm="COVER", lr0=lr), T=30, S=2, engine="step", keep_traj=False)
    th = np.zeros(6)
    for _ in range(30):
        x = th.copy()
        for _ in range(5):
            x = x - lr * w.H[0] @ (x - w.th[0])
        th = x
    chk("K=1 s=5 == local GD (FedNova rescale exact)", np.abs(r["th_final"] - th).max() < 1e-12)
    # 1c. heavy ball K=1 s=1 matches th+ = th + eta_s m, m = beta m - lr g
    r = simulate(w.__class__(**{**w.__dict__, "s": np.array([1])}), Algo(arm="COVER", lr0=lr, eta_s=0.7, beta=0.5),
                 T=40, S=2, engine="exact", keep_traj=False)
    th, mm = np.zeros(6), np.zeros(6)
    for _ in range(40):
        mm = 0.5 * mm - lr * w.H[0] @ (th - w.th[0])
        th = th + 0.7 * mm
    chk("K=1 heavy ball recursion", np.abs(r["th_final"] - th).max() < 1e-12)
    # 2. deterministic multi-client (p=1, q=0, rho*s integer, sigma=0): converges to the enumerated fixed point
    w = make_world(seed=1002, K=4, L=3, d=2, top_k=1, s=[8, 6, 4, 2], p=[1] * 4, q=[0] * 4,
                   weak=[False, False, True, True], sigma=0.0, gamma=0.4, h_het=0.5)
    for arm in ("COVER", "FedNova", "top-same"):
        al = Algo(arm=arm, rho=0.5, lr0=0.05)
        r = simulate(w, al, T=3000, S=1, engine="exact", keep_traj=False)
        fp, _ = mean_fixed_point(w, arm, rho=0.5, lr=0.05)
        chk(f"deterministic fixed point == linear solve ({arm})", np.abs(r["th_final"][0] - fp).max() < 1e-9,
            f"err={np.abs(r['th_final'][0]-fp).max():.1e}")
    # 3. GPT-2 constants: enumerated mean map vs generic MC mean map (same fixed point)
    w = make_world(seed=1003, L=4, d=2, top_k=2, sigma=0.0, gamma=0.3)
    al = Algo(arm="COVER", lr0=0.02)
    fp, _ = mean_fixed_point(w, "COVER", lr=0.02)
    _, _, fpmc = mean_map_mc(w, al, n=40000, seed=1004)
    rel = np.linalg.norm(fp - fpmc) / np.linalg.norm(fp)
    chk("GPT-2 constants: enumerated vs MC mean fixed point", rel < 0.03, f"rel={rel:.3f}")
    # 4. stationary mean with noise == enumerated fixed point; step engine == exact engine in law
    w = make_world(seed=1005, L=4, d=2, top_k=2, sigma=0.5, gamma=0.3)
    al = Algo(arm="COVER", lr0=0.02)
    fp, _ = mean_fixed_point(w, "COVER", lr=0.02)
    re = simulate(w, al, T=2000, S=200, engine="exact", seed=1006)
    rs = simulate(w, al, T=2000, S=200, engine="step", seed=1007)
    se = np.sqrt(np.diag(re["stat_cov"]) / (200 * 10))      # crude (autocorrelated) standard error
    chk("stationary mean (exact engine) ~ fixed point", np.abs(re["stat_mean"] - fp).max() < 6 * se.max(),
        f"maxdev={np.abs(re['stat_mean']-fp).max():.3e} se~{se.max():.1e}")
    rel_ex = abs(re["stat_excess"] - rs["stat_excess"]) / re["stat_excess"]
    chk("exact vs step engine stationary excess agree (5%)", rel_ex < 0.05,
        f"exact={re['stat_excess']:.4e} step={rs['stat_excess']:.4e} ({re['secs']:.1f}s vs {rs['secs']:.1f}s)")
    # 5. clip with |R_l|<=2 never binds at c=2
    w = make_world(seed=1008, K=2, L=2, d=2, top_k=1, s=[4, 2], p=[1, 1], q=[0, 0], weak=[False, False], sigma=2.0)
    r = simulate(w, Algo(arm="COVER-clip", lr0=0.05), T=200, S=50)
    st = r["stats"]
    chk("c=2 clip never binds with |R_l|<=2", st.get("clip_bind_R2", 0) == 0 and st.get("clip_bind_R1", 0) == 0)
    if verbose:
        print("SELFTEST", "OK" if ok else "FAILED")
    return ok


def main():
    ap = argparse.ArgumentParser(description="M0 simulator (falsifier)")
    ap.add_argument("cmd", choices=["selftest", "run", "fixedpoint"])
    ap.add_argument("--arms", nargs="+", default=["COVER", "FedNova"])
    ap.add_argument("--T", type=int, default=2000)
    ap.add_argument("--S", type=int, default=100)
    ap.add_argument("--seed", type=int, default=1000)
    ap.add_argument("--world_seed", type=int, default=1000)
    ap.add_argument("--L", type=int, default=12)
    ap.add_argument("--d", type=int, default=2)
    ap.add_argument("--gamma", type=float, default=0.3)
    ap.add_argument("--tau_low", type=float, default=1.0)
    ap.add_argument("--tau_top", type=float, default=1.0)
    ap.add_argument("--sigma", type=float, default=0.5)
    ap.add_argument("--noise", default="gauss")
    ap.add_argument("--lr0", type=float, default=0.02)
    ap.add_argument("--decay", type=float, default=None)
    ap.add_argument("--rho", type=float, default=GPT2["rho"])
    ap.add_argument("--eta_s", type=float, default=1.0)
    ap.add_argument("--beta", type=float, default=0.0)
    ap.add_argument("--clip", type=float, default=None)
    a = ap.parse_args()
    if a.cmd == "selftest":
        raise SystemExit(0 if selftest() else 1)
    w = make_world(seed=a.world_seed, L=a.L, d=a.d, gamma=a.gamma, tau_low=a.tau_low, tau_top=a.tau_top,
                   sigma=a.sigma, noise=a.noise)
    ts, Fs = w.opt()
    for arm in a.arms:
        al = Algo(arm=arm, rho=a.rho, eta_s=a.eta_s, beta=a.beta, lr0=a.lr0, decay=a.decay, clip=a.clip)
        if a.cmd == "fixedpoint":
            fp, _ = mean_fixed_point(w, arm.removesuffix("-clip"), rho=a.rho, lr=a.lr0)
            print(f"{arm:10s} mean fixed point excess F_pi(th_bar)-F* = {float(w.F(fp[None])[0]) - Fs:.4e}")
        else:
            r = simulate(w, al, T=a.T, S=a.S, seed=a.seed, part_seed=a.seed)
            print(f"{arm:10s} {summary(r)}")


if __name__ == "__main__":
    main()
