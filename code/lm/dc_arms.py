"""dc_arms.py - server-side logic of the new COVER arms on GPT-2, used by the reference path (fedlora_dc.py, built on
the frozen fedlora.py) and imported by the Flower code (code/fl), so the two cannot drift. Port of code/kill/dfc_smallnet.py (numpy reference) restricted to the variants adopted there:

  COVER-clip / FedNova-clip   baselines: the aggregation below is fedlora.run's, verbatim (pi weights, clip_reports,
                              FedNova delta, heavy ball); no z, no state.
  FedAvg-n                    naive baseline: n-weighted mean of raw deltas, crashed clients dropped (fedlora.run).
  EBDFC-k<r>[-clip]           COVER+DC: COVER allocation + empirical-Bayes drift-free control (02_math/08) with the
                              drift-aware Kalman offset memory of fixed drift q = r * s2 per round (02_math/09, "-k0.4").
  EBDFC-k<r>-dq-tz[-clip]     COVER+DC+DQ (02_math/10): target weights w* = (pi tau2 + mu)/(tau2 + v_k),
                              v_k = BATCH s2bar_k / n_k, in the aggregation AND the DC gauge mean; tau2 from the
                              same-round first-step z spread ("-tz", the adopted variant).
  COVER-dq[-clip]             COVER+DQ (no DC), same weights, z-spread tau2.
  -s<c> (on EBDFC arms)       GPT-2 dev knob, not in the small-net spec: correction multiplied by c (extra shrinkage).
  -cap<c> (on -dq arms)       direction #2 defence (02_math/12 Thm S4(a), swarm/strategic/ssim.py dq_w_cap): DQ weights
                              water-filled under the box w_k <= c * p_k (p = pi renormalised over the set), in the
                              aggregation AND the DC gauge mean. c = 2 is the adopted value ("-cap2").
  -tr<c> / -wu<R> (LM8)       server safeguards on any non-naive arm (e.g. COVER-tr2-clip), sg_step below: trust region
                              |eta_s buf_t| <= c x median of the last TR_WIN accepted update norms (global over the
                              updated blocks; the buffer is rescaled), and server-step warm-up eta_t = eta_s min(1,(t+1)/R).
                              State lives on the Arm object (one Arm per run), so code/fl's st=None call needs no change.
  -rtr<c>[-r0] (LM9)          robust trust region (sg_step): a capped round stores the reference itself (no ratchet),
                              the accepted norm redescends to max((c rho)^2/|u|, rho) outside the region, and -r0 gives
                              round 0 a reference from the per-layer minimum clipped report norm. Exclusive with -tr.
  -shat (on -dq arms)         direction #2 defence (12 Thm S4(c)): the server ignores the self-reported s2_k and uses a
                              server-side s2-hat per layer, common to all clients: the median of the round's reported s2
                              over >= 3 reporters (a single liar cannot move it outside the honest range; 12 S4(c)
                              "winsorise at the median"); with < 3 reporters the previous round's value (first rounds:
                              the minimum report). Used everywhere s2 enters the server: v_k = BATCH s2bar_k / n_k, the
                              tau2 noise term and the Kalman memory (Robs, q). ssim.py's DC-DQ-SAFE uses the true common
                              s2 (srat = 1); this is its estimable stand-in. Adopted defence: "-dq-tz-cap2-shat".
                              The self-reported n_k is still used (n is unidentifiable, 12 S3): only the cap bounds it.
A "block" is one GPT-2 layer (its three LoRA-B matrices, flattened and concatenated), as in fedlora.clip_reports.
Offsets z_k (first local step's minibatch gradient at the server point) and s2_k (per-coordinate noise variance of the
minibatch-mean gradient, from the two half-batch means: mean((g_a - g_b)^2)/4) come from the local solver of each path.
PP2 deployment: Sbar_t = sum_s eta_s (s+1)^2 S_s / sum_s eta_s (s+1)^2, evaluated from the same run.
Not ported: the 1/n offset memory (-g), -W (Prop-W), ageing (-a), -ka, -m, -dqg/-dqa/-dqn/-dqc, -rr.
"""
import re

import numpy as np
import torch

import fedlora as FL

L, K, BATCH = FL.L, FL.K, FL.BATCH
PI = FL.PI
DQ_WARM, DQ_EWMA = 5, 0.9            # as dfc_smallnet.py
VCAP = 1e3                           # min(V, 1e3) in the tau2 debiasing, as dfc_smallnet.py (never active at GPT-2 scale)


class Arm:
    def __init__(self, name):
        self.name = name
        base = name.removesuffix("-clip")
        self.clip = name.endswith("-clip")
        # LM8 server safeguards (-tr<c>, -wu<R>): stripped first, so existing names parse exactly as before
        self.tr, self.wu, self.sg_diag, self._tr_hist = None, None, None, []
        self.rtr, self.r0 = None, False                     # LM9 robust trust region (-rtr<c>, -r0), see sg_step
        toks = base.split("-")
        if any(_num(tk, "tr") or _num(tk, "wu") or _num(tk, "rtr") or tk == "r0" for tk in toks[1:]):
            keep = [toks[0]]
            for tk in toks[1:]:
                if _num(tk, "tr"):
                    self.tr = float(tk[2:])
                elif _num(tk, "wu"):
                    self.wu = int(tk[2:])
                elif _num(tk, "rtr"):
                    self.rtr = float(tk[3:])
                elif tk == "r0":
                    self.r0 = True
                else:
                    keep.append(tk)
            base = "-".join(keep)
            assert self.tr is None or self.tr >= 1.0, name
            assert self.wu is None or self.wu >= 1, name
            assert self.rtr is None or self.rtr >= 1.0, name
            assert not (self.tr is not None and self.rtr is not None), f"-tr and -rtr are exclusive: {name}"
            assert not self.r0 or self.rtr is not None, f"-r0 needs -rtr<c>: {name}"
            self.sg_diag = []
        self.sg = self.tr is not None or self.wu is not None or self.rtr is not None
        # direction #2 defences: tokens stripped before the original parser runs, so existing names parse as before
        self.cap, self.shat = None, False
        toks = base.split("-")
        if any(tk.startswith("cap") for tk in toks) or "shat" in toks:
            keep = []
            for tk in toks:
                if tk.startswith("cap") and tk[3:].replace(".", "", 1).isdigit():
                    self.cap = float(tk[3:])
                elif tk == "shat":
                    self.shat = True
                else:
                    keep.append(tk)
            base = "-".join(keep)
            assert "-dq" in base, f"-cap/-shat need a DQ arm: {name}"
            assert self.cap is None or self.cap >= 1.0, name
        self.dfc = base.startswith("EBDFC")
        self.dq = "-dq" in base
        self.kr = float(base.split("-k")[1].split("-")[0]) if "-k" in base else None
        # -s<c>: GPT-2 dev knob (not in the small-net spec): the DC correction is multiplied by c (extra shrinkage)
        # (16 Dec fix: only "-s<number>" is the knob; "-s" alone also matched "top-same"/"full-same" and crashed them)
        _m = re.search(r"-s(\d[\d.]*)", base)
        self.cs = float(_m.group(1)) if _m else 1.0
        if self.dfc:
            assert self.kr is not None, "only the Kalman memory -k<r> is ported"
            assert not self.dq or "-tz" in base, "only the z-spread DQ (-dq-tz) is ported"
            rest = base.replace("EBDFC", "").replace(f"-k{base.split('-k')[1].split('-')[0]}", "")
            if "-s" in base:
                rest = rest.replace(f"-s{base.split('-s')[1].split('-')[0]}", "")
            assert rest in ("", "-dq-tz"), f"unsupported EBDFC variant {name}"
        elif self.dq:
            assert base in ("COVER-dq", "COVER-dq-tz"), name
        else:
            assert base in ("FedNova", "COVER", "FedAvg-n", "top-same", "NoWeak", "full-same"), f"unsupported arm {name}"
        self.naive = base == "FedAvg-n"
        assert not (self.naive and self.clip), "FedAvg-n is never clipped"
        self.needs_z = self.dfc or self.dq
        self.alloc_arm = "COVER" if self.needs_z else (base + ("-clip" if self.clip else ""))  # FL.alloc strips "-clip"
        assert not (self.sg and self.naive), "the LM8 safeguards are not defined for FedAvg-n"


def _num(tk, pre):
    s = tk[len(pre):]
    return tk.startswith(pre) and len(s) > 0 and s.replace(".", "", 1).isdigit()


TR_WIN = 5          # -tr<c>: the trust-region reference is the median of the last TR_WIN accepted update norms


def rtr_accept(un, ref, c):
    """-rtr<c> accepted norm for a proposal of norm un against reference ref > 0 (Lean Audit.RobustTR): un inside the
    trust region (un <= c ref); outside it max((c ref)^2/un, ref), i.e. redescending (the further out, the shorter) with
    the reference length as floor. Returns (accepted norm, capped?)."""
    cap = c * ref
    if un <= cap:
        return un, False
    return max(cap * cap / un, ref), True


def sg_step(arm, theta, buf, deltas, t, hp, rep_ref=None):
    """LM8 server safeguard step (arms with -tr<c> and/or -wu<R>), replacing the heavy-ball loop of server_round.
    deltas: {l: [3 tensors]} FedNova deltas of the layers with reporters. With nb = beta*buf + delta (delta if plain):
      -wu<R>  server-step warm-up: eta_t = eta_s * min(1, (t+1)/R);
      -tr<c>  trust region: u = eta_t * nb over all updated layers; if |u| > c * median(last TR_WIN accepted |u|),
              nb is scaled by f = cap/|u| (the stored buffer too, so momentum does not carry the excess).
              No cap before the first accepted update (round 0).
      -rtr<c> robust trust region (LM9; fixes the two LM8 warm-up failures, the ratchet and the unprotected round 0):
              rho = median of the last TR_WIN STORED entries; accepted norm a = rtr_accept(|u|, rho, c), f = a/|u|;
              stored entry = |u| if uncapped, else rho (a capped round repeats the reference, so it cannot raise it:
              Lean RobustTR.stored_le_bound). Round 0 (empty history): rho_0 = eta_t * rep_ref with -r0 (rep_ref =
              lr tau_eff sqrt(sum_l min_k |y_hat_kl|^2), per-layer minimum clipped report norm, from server_round),
              else no cap.
    theta += eta_t * f * nb; buf <- f * nb (layers without reporters keep theta and buf, as in server_round)."""
    eta_s, beta = hp
    plain = eta_s == 1.0 and beta == 0.0
    eta = eta_s * (min(1.0, (t + 1) / arm.wu) if arm.wu is not None else 1.0)
    nb = {l: [d[j] if plain else beta * buf[l][j] + d[j] for j in range(3)] for l, d in deltas.items()}
    un = eta * float(sum(float((v.float() ** 2).sum()) for vs in nb.values() for v in vs)) ** 0.5
    f, cap = 1.0, None
    if arm.tr is not None and arm._tr_hist:
        cap = arm.tr * float(np.median(arm._tr_hist[-TR_WIN:]))
        f = min(1.0, cap / max(un, 1e-30))
    if arm.tr is not None and nb:
        arm._tr_hist.append(un * f)
    if arm.rtr is not None:
        if arm._tr_hist:
            ref = float(np.median(arm._tr_hist[-TR_WIN:]))
        else:
            ref = eta * rep_ref if (arm.r0 and rep_ref is not None and rep_ref > 0) else None
        capped = False
        if ref is not None and ref > 0:
            cap = arm.rtr * ref
            acc, capped = rtr_accept(un, ref, arm.rtr)
            if capped:
                f = acc / un
        if nb:
            arm._tr_hist.append(ref if capped else un)
    for l, vs in nb.items():
        for j in range(3):
            if not plain:
                buf[l][j].copy_(vs[j] * f if f != 1.0 else vs[j])
            theta[l][j] += (eta * f) * vs[j]
    e = (t, round(eta, 5), round(un, 5), None if cap is None else round(cap, 5), round(f, 5))
    if arm.rtr is not None:                                 # 6th entry: round-0 report reference (eta-free), if computed
        e = e + (None if rep_ref is None else round(float(rep_ref), 5),)
    arm.sg_diag.append(e)


def flat(ts):
    """three B tensors -> one flat fp32 vector (the block layout used for z, offsets and corrections)"""
    return torch.cat([t.reshape(-1) for t in ts]).float()


def split_like(v, shapes):
    out, i = [], 0
    for s in shapes:
        n = int(np.prod(s))
        out.append(v[i: i + n].view(s))
        i += n
    return out


def dq_weights(p, tau2, v):
    """Thm DQ1 weights on a subset (p renormalised), no cap; dfc_smallnet.dq_weights."""
    p = np.asarray(p, float)
    p = p / p.sum()
    d = 1.0 / (tau2 + np.asarray(v, float))
    mu = (1 - float((p * tau2 * d).sum())) / d.sum()
    return (p * tau2 + mu) * d


def dq_weights_cap(p, tau2, v, cap):
    """Thm DQ1 weights box-capped w <= cap * p (p renormalised), by water-filling on mu: 1-D port of
    swarm/strategic/ssim.py dq_w_cap (capped clients are fixed at cap * p, mu re-solved on the free ones)."""
    p = np.asarray(p, float)
    p = p / p.sum()
    d = 1.0 / (tau2 + np.asarray(v, float))
    capped = np.zeros(len(p), bool)
    w = p.copy()
    for _ in range(len(p)):
        free = ~capped
        if not free.any():
            break
        mu = (1 - float((cap * p[capped]).sum()) - float((p[free] * tau2 * d[free]).sum())) / float(d[free].sum())
        w = np.where(free, (p * tau2 + mu) * d, cap * p)
        new = free & (w > cap * p * (1 + 1e-12))
        if not new.any():
            break
        capped |= new
    return np.minimum(w, cap * p)


class DCState:
    """Per-run server state of the DC / DQ arms (offset memory, shrinkage, DQ moments) and diagnostics."""

    def __init__(self, arm, dims, dev):
        self.arm, self.dims, self.dev = arm, dims, dev
        self.dh = [[torch.zeros(dims[l], device=dev) for l in range(L)] for _ in range(K)]
        self.nn = np.zeros((K, L))
        self.V = np.full((K, L), 1e6)
        self.lam = np.zeros((K, L))
        self.tau2 = np.zeros(L)
        self.s2last = np.zeros(L)
        self.nk = FL.N_TRAIN.astype(float)
        self.s2bar = np.full((K, L), np.nan)
        self.zq, self.zn, self.zd, self.tau2pop = np.zeros(L), np.zeros(L), np.zeros(L), np.zeros(L)
        self.corr = None
        self.shat = np.full(L, np.nan)                      # -shat: server-side common s2-hat per layer
        self.diag = dict(corr_rel=[], lam=[], tau2_s2=[], wmax=[])

    def server_s2(self, reps, s2s):
        """-shat: replace every reported s2_k,l by the server's s2-hat_l (median over >= 3 reporters, else the previous
        value, else the minimum report). Returns a dict shaped like s2s."""
        out = {k: {} for k in s2s}
        for l in range(L):
            ks = [k for k in reps if k in s2s and l in s2s[k]]
            if not ks:
                continue
            vals = np.array([s2s[k][l] for k in ks], float)
            if len(ks) >= 3:
                self.shat[l] = float(np.median(vals))
            elif not np.isfinite(self.shat[l]):
                self.shat[l] = float(vals.min())
            for k in ks:
                out[k][l] = float(self.shat[l])
        return out

    def vk(self, l):
        return BATCH * self.s2bar[:, l] / self.nk

    def dqw(self, ks, l, t):
        ks = list(ks)
        v = self.vk(l)[ks]
        ok = np.isfinite(v)
        p = np.array([PI[k] for k in ks])
        p = p / p.sum()
        if ok.sum() < 1 or t < DQ_WARM:
            return p
        w = p.copy()
        if self.arm.cap is not None:
            w[ok] = p[ok].sum() * dq_weights_cap(p[ok], self.tau2pop[l], v[ok], self.arm.cap)
        else:
            w[ok] = p[ok].sum() * dq_weights(p[ok], self.tau2pop[l], v[ok])
        return w

    def corrections(self, t):
        """corr[k][l] (flat) = -(lam_k dh_k - sum_j w_j lam_j dh_j); local runs use g + corr. None for non-DC arms."""
        if not self.arm.dfc:
            return None
        cbar = []
        for l in range(L):
            wg = self.dqw(range(K), l, t) if self.arm.dq else PI
            cbar.append(sum(float(wg[j] * self.lam[j, l]) * self.dh[j][l] for j in range(K)))
        cs = self.arm.cs
        self.corr = [[(cbar[l] - float(self.lam[k, l]) * self.dh[k][l]) * cs if cs != 1.0 else
                      cbar[l] - float(self.lam[k, l]) * self.dh[k][l] for l in range(L)] for k in range(K)]
        return self.corr

    # ------------------------------------------------------------ after the local runs, before the aggregation
    def dq_moments(self, reps, zs, s2s):
        for k in reps:
            for l in s2s[k]:
                self.s2bar[k, l] = s2s[k][l] if np.isnan(self.s2bar[k, l]) else \
                    DQ_EWMA * self.s2bar[k, l] + (1 - DQ_EWMA) * s2s[k][l]
        for l in range(L):                                  # -tz (and COVER-dq): z-spread tau2 of the population
            ks = [k for k in reps if l in reps[k]]
            if len(ks) < 2:
                continue
            p = np.array([PI[k] for k in ks])
            p = p / p.sum()
            zbar = sum(float(pk) * zs[k][l] for pk, k in zip(p, ks))
            Qz = float(sum(float(pk) * ((zs[k][l] - zbar) ** 2).mean() for pk, k in zip(p, ks)))
            nz = float(sum(pk * (1 - pk) * (s2s[k][l] + self.vk(l)[k]) for pk, k in zip(p, ks)))
            dz = 1 - float((p ** 2).sum())
            if self.zd[l] == 0:
                self.zq[l], self.zn[l], self.zd[l] = Qz, nz, dz
            else:
                self.zq[l] = DQ_EWMA * self.zq[l] + (1 - DQ_EWMA) * Qz
                self.zn[l] = DQ_EWMA * self.zn[l] + (1 - DQ_EWMA) * nz
                self.zd[l] = DQ_EWMA * self.zd[l] + (1 - DQ_EWMA) * dz
            self.tau2pop[l] = max((self.zq[l] - self.zn[l]) / self.zd[l], 0.0)

    # ------------------------------------------------------------ after the server step: Kalman memory
    def kalman(self, reps, zs, s2s):
        for l in range(L):
            ks = [k for k in reps if l in reps[k]]
            if len(ks) >= 2:                                # a lone reporter's e_k = dh_k carries no information
                s2l = float(np.mean([s2s[k][l] for k in ks]))
                self.s2last[l] = s2l
                pn = np.array([PI[k] for k in ks])
                pn = pn / pn.sum()
                chat = sum(float(p) * (zs[k][l] - self.dh[k][l]) for p, k in zip(pn, ks))
                sp2 = float((pn ** 2).sum())
                for p, k in zip(pn, ks):
                    e = zs[k][l] - chat
                    Robs = s2l * (1 - 2 * p + sp2)          # noise variance of z_k - chat
                    self.nn[k, l] += 1
                    if self.nn[k, l] == 1:                  # flat prior: first report taken as is
                        gain, Vpost = 1.0, Robs
                    else:                                   # V holds the predicted variance P^-
                        gain = self.V[k, l] / max(self.V[k, l] + Robs, 1e-300)
                        Vpost = (1 - gain) * self.V[k, l]
                    self.dh[k][l] = self.dh[k][l] + float(gain) * (e - self.dh[k][l])
                    self.V[k, l] = Vpost
            seen = [k for k in range(K) if self.nn[k, l] > 0]
            if not seen:
                continue
            q = self.arm.kr * self.s2last[l]
            pk = np.array([PI[k] for k in seen])
            pk = pk / pk.sum()
            dbar = sum(float(p) * self.dh[k][l] for p, k in zip(pk, seen))
            Q = float(sum(float(p) * ((self.dh[k][l] - dbar) ** 2).mean() for p, k in zip(pk, seen)))
            Vt = float(sum(p * (1 - p) * min(self.V[k, l], VCAP) for p, k in zip(pk, seen)))
            dd = 1 - float((pk ** 2).sum())
            self.tau2[l] = max((Q - Vt) / dd, 0.0) if dd > 1e-9 else 0.0
            for k in seen:                                  # predict to theta_{t+1}: absent clients age
                self.V[k, l] += q
                self.lam[k, l] = self.tau2[l] / (self.tau2[l] + self.V[k, l])

    def record(self, reps, zs):
        """diagnostics of this round: mean rms(corr_k,l)/rms(z_k,l), mean lambda, mean tau2/s2 over layers."""
        if self.arm.dfc and self.corr is not None:
            r = [float(self.corr[k][l].norm() / zs[k][l].norm().clamp_min(1e-30)) for k in zs for l in zs[k]]
            self.diag["corr_rel"].append(round(float(np.mean(r)), 5) if r else 0.0)
            seen = self.nn > 0
            self.diag["lam"].append(round(float(self.lam[seen].mean()), 5) if seen.any() else 0.0)
            ok = self.s2last > 0
            self.diag["tau2_s2"].append(round(float((self.tau2[ok] / self.s2last[ok]).mean()), 5) if ok.any() else 0.0)


def server_round(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=None):
    """One server step on one run. theta/buf: [l][j] tensors updated IN PLACE (reference lists or engine views).
    For baseline arms (st None) this is fedlora.run's aggregation verbatim (pi weights, clip, FedNova delta, heavy ball;
    the buffer is written in place instead of rebound, same arithmetic)."""
    eta_s, beta = hp
    plain = eta_s == 1.0 and beta == 0.0
    if st is not None and arm.shat:
        s2s = st.server_s2(reps, s2s)
    if st is not None and arm.dq:
        st.dq_moments(reps, zs, s2s)
    wmax, sg_deltas, rep_min2 = [], {}, 0.0
    for l in range(L):
        ks = [k for k in reps if l in reps[k]]
        if not ks:
            continue
        if arm.naive:                                       # FedAvg-n: n-weighted raw deltas (fedlora.run verbatim)
            w = FL.N_FRAC[ks] / FL.N_FRAC[ks].sum()
            delta = [sum(float(wi) * raws[k][l][j] for wi, k in zip(w, ks)) for j in range(3)]
            for j in range(3):
                if plain:
                    theta[l][j] += delta[j]
                else:
                    buf[l][j].copy_(beta * buf[l][j] + delta[j])
                    theta[l][j] += eta_s * buf[l][j]
            continue
        if st is not None and arm.dq:
            w = st.dqw(ks, l, t)
            wmax.append(float(np.max(w / (PI[ks] / PI[ks].sum()))))
        else:
            w = PI[ks] / PI[ks].sum()
        ys = [reps[k][l] for k in ks]
        if arm.clip:
            ys = FL.clip_reports(ys)
        if arm.rtr is not None and not arm._tr_hist:        # -rtr round-0 reference: per-layer min report norm
            rep_min2 += min(float(sum(float((v.float() ** 2).sum()) for v in y)) for y in ys)
        delta = [-lr * tau_eff * sum(float(wi) * y[j] for wi, y in zip(w, ys)) for j in range(3)]
        if arm.sg:                                          # LM8 safeguard: applied after all layers (global norm)
            sg_deltas[l] = delta
            continue
        for j in range(3):
            if plain:
                theta[l][j] += delta[j]
            else:
                buf[l][j].copy_(beta * buf[l][j] + delta[j])
                theta[l][j] += eta_s * buf[l][j]
    if arm.sg:
        if arm.rtr is not None and not arm._tr_hist and sg_deltas:
            sg_step(arm, theta, buf, sg_deltas, t, hp, rep_ref=lr * tau_eff * rep_min2 ** 0.5)
        else:
            sg_step(arm, theta, buf, sg_deltas, t, hp)
    if st is not None:
        if arm.dq:
            st.diag["wmax"].append(round(float(np.max(wmax)), 4) if wmax else 1.0)
        st.record(reps, zs)
        if arm.dfc:
            st.kalman(reps, zs, s2s)


class PP2:
    """Sbar_t = sum_{s<=t} eta_s (s+1)^2 S_s / sum eta_s (s+1)^2 (eta_s = local lr of round s); S_0 = 0 term included.
    theta: [l][j] tensors (reference) or (R, out, r) stacks (engine) - the same code."""

    def __init__(self, theta, lr0):
        self.num = [[lr0 * v.detach().clone() for v in th] for th in theta]
        self.den = lr0

    def update(self, theta, t, lr0, decay):
        es = lr0 / (1 + (t + 1) / decay) * (t + 2) ** 2              # weight of S_{t+1}
        for l in range(L):
            for j in range(3):
                self.num[l][j].add_(theta[l][j].detach(), alpha=es)
        self.den += es

    def theta(self):
        return [[v / self.den for v in th] for th in self.num]
