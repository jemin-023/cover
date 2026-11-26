"""asim.py — wall-clock and asynchronous (FedBuff-style) extension of swarm/conductor2/qsim.py (exact M0).
For 02_math/11_async_wallclock.md.  Dev seeds only: M0 block 8100-8199.

Device/time model (hypotheses W1-W3 of 02_math/11):
- Client k does V[k] full-depth local steps per time unit.  V = COVER's expected step allocation, so a COVER job
  lasts ~1 time unit on every device (COVER's allocation equalises job time by construction).
- A job of a steps lasts a/V[k] * J + COMM, J ~ Gamma(4)/4 iid (CV 0.5), COMM = 0.1.
- Sync: presence ~ Bern(p_k) per round, crash w.p. q_k (a <- floor(f a), at time f*dur); the round lasts until the last
  present client is done (+COMM).  Deadline D: steps done = min(a, floor(V D / J)) ('fill' = no cap).
- Async: clients run jobs back to back; after each job, w.p. 1-p_k the client is offline for Exp(1) time units.
  Each job downloads the current server version.  Server flushes when M non-empty reports are buffered.
- lr(t) = lr0/(1 + t/20) with t in time units (a job uses lr at its start; a server step uses lr at flush).
- Metric: mean over wall-clock t in {25,30,35,40} of E[F_pi(theta_t) - F*], theta_t = server model at time t.

Memory (COVER+DC arms): drift-aware Kalman offset memory of 02_math/09 (q = Q0 * s^2 per time unit, Q0 = 0.4, the
"safe" fixed-q setting), shrinkage lam_k = tau2/(tau2 + P_k), gauge-free correction frozen at download time.
Async offset measurement: z_k (first-step gradient at the downloaded version) is sent with the report (no protocol
change).  'grouped' pools z's by DOWNLOAD version (same theta -> exact differences, Lemma C1); 'mixed' pools by the
flush buffer they arrive in (mixed versions; the naive port).  Staleness-aware gain (Prop C2): roll P back by
Q_tau = q*(t_arrival - t_download), update, roll forward.
"""
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "conductor2"))
from qsim import World, GPT2  # noqa: E402

K = 5
PI = GPT2["pi"]
SS = GPT2["s"].astype(float)
WEAK = GPT2["weak"]
RHO = GPT2["rho"]
ACOV = np.where(WEAK, RHO * SS, SS)        # expected COVER steps per round (full depth)
V = ACOV.copy()                            # speed: steps per time unit
COMM = 0.1
JSHAPE = 4.0
EVALS = (25, 30, 35, 40)
TGRID = np.arange(1, 41)
L = 512                                    # version ring for offset pools


def lr_at(t, lr0=0.2, decay=20.0):
    return lr0 / (1.0 + t / decay)


def steps_for(rule, k, U):
    """steps for clients k (int array) with uniforms U (same shape)"""
    if isinstance(rule, np.ndarray):
        return rule[k].astype(int)
    if rule == "cover":
        return np.where(WEAK[k], np.floor(RHO * SS[k] + U), SS[k]).astype(int)
    if rule.startswith("steps"):
        return np.full(k.shape, int(rule[5:]))
    raise ValueError(rule)


def mean_steps(rule):
    if isinstance(rule, np.ndarray):
        return rule.astype(float)
    if rule == "cover":
        return ACOV.copy()
    return np.full(K, float(rule[5:]))


class Mem:
    """Kalman offset memory (02_math/09 K1) per (sample, client, coord)."""

    def __init__(self, S, s2, q0, aware=True, lam1=False):
        self.lam1 = lam1
        self.dh = np.zeros((S, K, 2))
        self.P = np.full((S, K, 2), np.inf)
        self.n = np.zeros((S, K))
        self.R = s2[None, :]
        self.q = q0 * s2[None, None, :]
        self.aware = aware

    def age(self, dt):
        dt = np.asarray(dt, float)
        self.P = self.P + self.q * (dt[:, None, None] if dt.ndim == 1 else dt)

    def update(self, si, k, e, Q):
        """si sample idx (n,), k int or (n,), e (n,2), Q (n,2) drift accumulated over the staleness window"""
        if len(si) == 0:
            return
        P = self.P[si, k]
        first = (self.n[si, k] == 0)[:, None]
        Ps = np.maximum(P - Q, 0.0) if self.aware else P
        with np.errstate(invalid="ignore"):
            Kg = np.where(first, 1.0, Ps / (Ps + self.R))
            dh = self.dh[si, k]
            self.dh[si, k] = np.where(first, e, dh + Kg * (e - dh))
            Pn = np.where(first, np.broadcast_to(self.R, Ps.shape), (1 - Kg) * Ps)
        self.P[si, k] = Pn + (Q if self.aware else 0.0)
        self.n[si, k] += 1

    def corr(self):
        seen = self.n > 0
        ws = PI[None, :] * seen
        wt = np.maximum(ws.sum(1), 1e-12)[:, None]
        dbar = (ws[:, :, None] * self.dh).sum(1) / wt
        spread = (ws[:, :, None] * (self.dh - dbar[:, None]) ** 2).sum(1) / wt
        Pc = np.where(seen[:, :, None], np.minimum(self.P, 1e3), 0.0)
        vbar = (ws[:, :, None] * Pc).sum(1) / wt
        tau2 = np.maximum(spread - vbar, 0.0)[:, None, :]
        lam = np.where(seen[:, :, None], tau2 / (tau2 + np.where(seen[:, :, None], self.P, 1.0)), 0.0)
        if self.lam1:
            lam = np.where(seen[:, :, None], 1.0, 0.0)
        dl = lam * self.dh
        return -(dl - np.einsum("k,skd->sd", PI, dl)[:, None, :])   # added to the local gradient: g - v_k


def local_run(world, si, ki, th0, a, lr, cv, sd, rng):
    """plain SGD from th0 (n,2) for a (n,) steps with correction cv (n,2); returns y, z"""
    n = len(si)
    h = world.h[si, ki]
    thk = world.th[si, ki]
    x = th0.copy()
    z = np.zeros((n, 2))
    amax = int(a.max()) if n else 0
    for j in range(amax):
        gr = h * (x - thk) + sd * rng.standard_normal((n, 2))
        if j == 0:
            z = gr.copy()
        act = (j < a)[:, None]
        x = np.where(act, x - lr[:, None] * (gr + cv), x)
    y = (th0 - x) / (lr[:, None] * np.maximum(a, 1)[:, None])
    return y, z


def _record(rec, th, world, t_old, t_new, mask):
    """F at wall time e = model after the last update completed <= e."""
    Fv = None
    for e in TGRID:
        sel = mask & (t_old <= e) & (t_new > e)
        if sel.any():
            if Fv is None:
                Fv = world.F(th) - world.Fstar
            rec[e][sel] = Fv[sel]


def _finish(rec):
    curve = np.array([np.nanmean(rec[e]) for e in TGRID])
    vals = np.mean([rec[e] for e in EVALS], 0)
    return dict(metric=float(np.nanmean(vals)), se=float(np.nanstd(vals) / np.sqrt(np.isfinite(vals).sum())),
                curve=curve.tolist())


# ------------------------------------------------------------------------------------------------ synchronous
def run_sync(world, eta_s, beta, seed, dc=False, D=None, fill=False, ns=1.0, q0=0.4, T=40.0, lr0=0.2, lam1=False):
    c = world.c
    p, q = c["p"], c["q"]
    rng = np.random.default_rng([seed, 11])
    S = world.S
    th = np.zeros((S, 2)); m = np.zeros((S, 2)); tnow = np.zeros(S)
    s2 = world.s2 * ns ** 2
    sd = np.sqrt(s2)
    mem = Mem(S, s2, q0, lam1=lam1) if dc else None
    rec = {e: np.full(S, np.nan) for e in TGRID}
    tau_eff = float(PI @ (V * D if (fill and D is not None) else ACOV))
    kk = np.tile(np.arange(K), (S, 1))
    while (tnow < T).any():
        act = tnow < T
        lr = lr_at(tnow, lr0)
        U = rng.random((S, K))
        J = rng.gamma(JSHAPE, 1 / JSHAPE, (S, K))
        if fill:
            a = np.floor(V * D / J).astype(int)
        else:
            a = steps_for("cover", kk, U)
            if D is not None:
                a = np.minimum(a, np.floor(V * D / J).astype(int))
        dur = a / V * J
        pres = rng.random((S, K)) < p
        crash = rng.random((S, K)) < q
        f = rng.random((S, K))
        a = np.where(crash, np.floor(f * a).astype(int), a)
        dur = np.where(crash, f * dur, dur)
        a = np.where(pres, a, 0)
        rep = a > 0
        rt = np.where(pres.any(1), np.where(pres, dur, 0).max(1), 1.0) + COMM
        if D is not None:
            rt = np.minimum(rt, D + COMM)
        cv = mem.corr() if dc else np.zeros((S, K, 2))
        x = np.repeat(th[:, None, :], K, 1)
        z = np.zeros((S, K, 2))
        for j in range(int(a.max())):
            gr = world.h * (x - world.th) + sd * rng.standard_normal((S, K, 2))
            if j == 0:
                z = gr.copy()
            x = np.where((j < a)[:, :, None], x - lr[:, None, None] * (gr + cv), x)
        y = (th[:, None, :] - x) / (lr[:, None, None] * np.maximum(a, 1)[:, :, None])
        w = PI[None, :] * rep
        tot = w.sum(1)
        has = (tot > 0) & act
        g = tau_eff * (w[:, :, None] * y).sum(1) / np.where(tot > 0, tot, 1)[:, None]
        _record(rec, th, world, tnow, tnow + rt, act)
        m = np.where(has[:, None], beta * m - lr[:, None] * g, m)
        th = np.where(has[:, None], th + eta_s * m, th)
        if dc:
            nrep = rep.sum(1)
            ok = rep & (nrep >= 2)[:, None] & act[:, None]
            wr = PI[None, :] * ok
            tw = np.maximum(wr.sum(1), 1e-12)[:, None]
            chat = (wr[:, :, None] * (z - mem.dh)).sum(1) / tw
            e = z - chat[:, None, :]
            for k in range(K):
                si = np.nonzero(ok[:, k])[0]
                mem.update(si, k, e[si, k], np.zeros((len(si), 2)))
            mem.age(np.where(act, rt, 0.0))
        bad = ~np.isfinite(th).all(1) | (np.abs(th).max(1) > 1e6)
        th[bad] = 1e6
        tnow = tnow + np.where(act, rt, 0.0)
    return _finish(rec)


# ------------------------------------------------------------------------------------------------ asynchronous
def run_async(world, eta_s, beta, seed, rule="cover", w="pi", M=3, dc=False, group="grouped", aware=True,
              ns=1.0, q0=0.4, T=40.0, dt=0.02, lr0=0.2, lr_const=None, offline=True, avg_from=None, lam1=False):
    """w: 'pi' = pi-weights renormalised over the buffer (COVER weights; = FedBuff mean when pi is uniform);
    'ht' = Horvitz-Thompson c_k = pi_k / (M Lam_k) with Lam estimated online from report counts (unnormalised);
    'htk' = HT with the true long-run Lam (checks only, needs world.lam)."""
    c = world.c
    p, q = c["p"], c["q"]
    rng = np.random.default_rng([seed, 13])
    S = world.S
    s2 = world.s2 * ns ** 2
    sd = np.sqrt(s2)
    th = np.zeros((S, 2)); m = np.zeros((S, 2)); ver = np.zeros(S, int)
    busy = np.zeros((S, K), bool); t_arr = np.zeros((S, K)); nstart = np.zeros((S, K))
    Y = np.zeros((S, K, 2)); Z = np.zeros((S, K, 2)); A = np.zeros((S, K), int)
    SV = np.zeros((S, K), int); T0 = np.zeros((S, K))
    bw = np.zeros(S); by = np.zeros((S, 2)); bcnt = np.zeros(S, int)
    cnt = np.zeros((S, K))
    tau_eff = float(PI @ mean_steps(rule))
    mem = Mem(S, s2, q0, aware, lam1=lam1) if dc else None
    psum = np.zeros((S, L, 2)); pw = np.zeros((S, L)); pcnt = np.zeros((S, L), int)
    fk = np.zeros((S, L), int); fz = np.zeros((S, L, 2)); ft0 = np.zeros((S, L))
    rec = {e: np.full(S, np.nan) for e in TGRID}
    allS = np.ones(S, bool)
    acc = np.zeros((S, 2)); nacc = 0
    nflush = np.zeros(S)
    ticks = np.arange(0.0, T + dt / 2, dt)
    for it, t in enumerate(ticks):
        _record(rec, th, world, np.full(S, t - dt + 1e-9), np.full(S, t + 1e-9), allS)
        if avg_from is not None and t >= avg_from:
            acc += th; nacc += 1
        lrt = lr_const if lr_const is not None else lr_at(t, lr0)
        arrived = busy & (t_arr <= t)
        for k in range(K):
            si = np.nonzero(arrived[:, k])[0]
            if len(si) == 0:
                continue
            busy[si, k] = False
            r = A[si, k] > 0
            sr = si[r]
            if len(sr):
                cnt[sr, k] += 1
                if w == "pi":
                    cw = np.full(len(sr), PI[k])
                elif w == "ht":
                    lam_hat = (cnt[sr, k] + 1.0) / (cnt[sr].sum(1) + K)
                    cw = PI[k] / (M * lam_hat)
                elif w == "htk":
                    cw = np.full(len(sr), PI[k] / (M * world.lam[k]))
                else:
                    raise ValueError(w)
                bw[sr] += cw
                by[sr] += cw[:, None] * Y[sr, k]
                bcnt[sr] += 1
                if dc:
                    key = SV[sr, k] if group == "grouped" else ver[sr]
                    okv = (ver[sr] - SV[sr, k]) < L - 1
                    sr2 = sr[okv]; key = key[okv]
                    sl = key % L
                    zk = Z[sr2, k]
                    psum[sr2, sl] += PI[k] * (zk - mem.dh[sr2, k])
                    pw[sr2, sl] += PI[k]
                    pcnt[sr2, sl] += 1
                    c1 = pcnt[sr2, sl] == 1
                    fk[sr2[c1], sl[c1]] = k; fz[sr2[c1], sl[c1]] = zk[c1]; ft0[sr2[c1], sl[c1]] = T0[sr2[c1], k]
                    c2 = pcnt[sr2, sl] >= 2
                    if c2.any():
                        s2i, sl2 = sr2[c2], sl[c2]
                        chat = psum[s2i, sl2] / pw[s2i, sl2][:, None]
                        Qk = mem.q[0] * (t - T0[s2i, k])[:, None]
                        mem.update(s2i, k, zk[c2] - chat, Qk)
                        c3 = pcnt[s2i, sl2] == 2
                        for j in range(K):
                            sel = c3 & (fk[s2i, sl2] == j)
                            if sel.any():
                                s3, sl3 = s2i[sel], sl2[sel]
                                Qj = mem.q[0] * (t - ft0[s3, sl3])[:, None]
                                mem.update(s3, j, fz[s3, sl3] - chat[sel], Qj)
                # flush
                fl = sr[bcnt[sr] >= M]
                if len(fl):
                    if w == "pi":
                        g = tau_eff * by[fl] / bw[fl][:, None]
                    else:
                        g = tau_eff * by[fl]
                    m[fl] = beta * m[fl] - lrt * g
                    th[fl] = th[fl] + eta_s * m[fl]
                    bad = ~np.isfinite(th[fl]).all(1) | (np.abs(th[fl]).max(1) > 1e6)
                    th[fl[bad]] = 1e6
                    ver[fl] += 1
                    nflush[fl] += 1
                    bw[fl] = 0; by[fl] = 0; bcnt[fl] = 0
                    nsl = ver[fl] % L
                    psum[fl, nsl] = 0; pw[fl, nsl] = 0; pcnt[fl, nsl] = 0
            off = (rng.random(len(si)) > p[k]) if offline else np.zeros(len(si), bool)
            nstart[si, k] = t + np.where(off, rng.exponential(1.0, len(si)), 0.0)
        st = ~busy & (nstart <= t)
        si, ki = np.nonzero(st)
        if len(si):
            a = steps_for(rule, ki, rng.random(len(si)))
            J = rng.gamma(JSHAPE, 1 / JSHAPE, len(si))
            dur = a / V[ki] * J
            crash = rng.random(len(si)) < (q[ki] if offline else 0.0)
            f = rng.random(len(si))
            a = np.where(crash, np.floor(f * a).astype(int), a)
            dur = np.where(crash, f * dur, dur) + COMM
            lr = np.full(len(si), lrt)
            cv = mem.corr()[si, ki] if dc else np.zeros((len(si), 2))
            y, z = local_run(world, si, ki, th[si], a, lr, cv, sd, rng)
            Y[si, ki] = y; Z[si, ki] = z; A[si, ki] = a; SV[si, ki] = ver[si]; T0[si, ki] = t
            busy[si, ki] = True; t_arr[si, ki] = t + dur
        if dc:
            mem.age(dt)
    out = _finish(rec)
    out["flushes"] = float(nflush.mean())
    out["report_frac"] = (cnt.sum(0) / cnt.sum()).tolist()
    if avg_from is not None:
        out["th_avg"] = acc / max(nacc, 1)
    return out
