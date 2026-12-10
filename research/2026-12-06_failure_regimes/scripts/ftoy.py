"""ftoy: a numpy caricature of the GPT-2 harness (code/lm/fedlora.py + dc_arms rtr2-r0), for Phase-2 regime probes.

Everything here is [toy only]. It inherits the toy's known transfer limits: blocks are separable quadratics, so the
coverage floor holds by construction (on GPT-2 separability is unproven, 3 Dec audit #8), and curvature is fixed (no
progressive sharpening, no saturation of a real LM). A toy result can show a mechanism is possible or falsify a claim
about it; it cannot establish a GPT-2 result.

Model. 5 domains d, L blocks (bottom 0 .. top L-1), D coords per block. Domain loss f_d = 1/2 sum_l h_dl |x_l - c_dl|^2.
Client k trains on a mixture M[k, d] of domains (counts C[k, d]); its loss is sum_d M_kd f_d. Test objective: client k's
test set is the mixture T[k, d]; F = (1/5) sum_k test loss_k, reported as excess over min F. Start x = 0 (pretrained).
Harness mirrored from fedlora.py: budgets 40/20/10/4/2, availability 1/.9/.8/.6/.5, mid-round crash 0/5/10/30/30 % (a
crashed client reports its partial work, except FedAvg-n), lr = lr0/(1+t/20), T = 40, weak clients 3, 4.
Arms (server rules copied from fedlora.run / clip_reports / the D1 toy's rtr):
  TOP     FedNova-clip: weak clients train only the top block for s steps; per block, uniform mean of FedNova reports
          y = (x0 - x)/(lr*steps) over the block's reporters, each capped at 2 x the block's median report norm;
          delta = -lr * tau_eff * mean, tau_eff = pi @ budgets (constant, as fedlora); heavy ball (eta_s, beta).
  COVER   COVER-clip: weak clients take floor(0.7 s + u) full-depth steps (u shared across arms), rest as TOP.
  SAFE2   COVER + robust server trust region rtr2-r0 (ref = median of last 5 stored step norms, round-0 ref from the
          minimum clipped report norms; capped rounds store the ref; accepted norm max((2 ref)^2/u, ref)).
  FEDAVG  naive FedAvg-n: weak top-only, raw deltas weighted by data size n_k, no clip, crashed reports dropped,
          plain server step (1, 0) unless hp is given.
Metrics: F (mean of the last 4 eval marks), per-client test loss, blow-up (an eval mark above F(x0) or non-finite),
Fmax (largest F over every round, to catch transients between marks).
"""
import numpy as np

K, L, D = 5, 6, 8
S = np.array([40, 20, 10, 4, 2])
AV = np.array([1.0, .9, .8, .6, .5])
MD = np.array([0.0, .05, .1, .3, .3])
NB = np.array([2000, 800, 600, 400, 200], float)
WEAK = [3, 4]
TOPB = L - 1
CR = 0.7
TAU_EFF = float(S.mean())
MOM = [(1.0, 0.0), (0.3, 0.5), (1.0, 0.5), (0.1, 0.9)]
MARKS = (10, 20, 25, 30, 35, 40)


def make_world(seed, rho=1.0, test_rho=None, n=NB, weak_scale=2.5, low_scale=1.0, move=0.0, perm=None,
               shared=2.0, low_all=0.5):
    """rho: own-domain fraction of train data (rest uniform mixture, as fedlora.make_world). test_rho: same for test
    (default rho). weak_scale: offset scale of the weak devices' domains (X-like: far from the rest). low_scale:
    extra factor on the weak domains' LOWER-block offsets only (headroom that only full depth can reach).
    shared: scale of a fine-tuning shift common to all domains (start x = 0 is far from every optimum).
    low_all: scale of every domain's own offset in the lower blocks relative to the top block (lower layers less
    domain-specific). shared and low_all are calibration knobs fitted to the GPT-2 X/H/S1 pattern (p2_calibrate).
    move: fraction of each weak domain's data moved to the strong clients (in proportion to their size), keeping
    the weak clients' own data pure. perm: domain held by each client (default identity)."""
    rng = np.random.default_rng([seed, 11])
    h = np.exp(rng.normal(0, .3, (K, L)))
    c = rng.normal(0, 1, (K, L, D))
    c[:, :TOPB] *= low_all
    mu = shared * rng.normal(0, 1, (L, D))
    perm = np.arange(K) if perm is None else np.asarray(perm)
    wd = perm[WEAK]                                     # domains held by the weak devices
    c[wd] *= weak_scale
    c[np.ix_(wd, np.arange(TOPB))] *= low_scale
    c = c + mu[None]
    n = np.asarray(n, float)
    own = np.zeros((K, K))
    own[np.arange(K), perm] = 1
    C = n[:, None] * (rho * own + (1 - rho) / K)
    for d in wd:
        holder = int(np.where(perm == d)[0][0])
        amt = move * C[holder, d]
        C[holder, d] -= amt
        strong = [k for k in range(K) if k not in WEAK]
        C[strong, d] += amt * n[strong] / n[strong].sum()
    M = C / C.sum(1, keepdims=True)
    tr = rho if test_rho is None else test_rho
    Tm = tr * own + (1 - tr) / K
    Hk = M @ h                                           # K x L client curvature
    opt = np.einsum("kd,dl,dlj->klj", M, h, c) / Hk[:, :, None]
    Wd = Tm.mean(0)                                      # test weight of each domain in F
    return dict(h=h, c=c, M=M, C=C, T=Tm, Hk=Hk, opt=opt, Wd=Wd, n=C.sum(1), wd=wd,
                weak_share=float(C[WEAK][:, wd].sum() / C[:, wd].sum()))


def dom_loss(x, w):
    return 0.5 * (w["h"][:, :, None] * (x[None] - w["c"]) ** 2).sum((1, 2))      # per domain


def F_and_clients(x, w):
    fd = dom_loss(x, w)
    hw = (w["Wd"][:, None] * w["h"])
    xs = (hw[:, :, None] * w["c"]).sum(0) / hw.sum(0)[:, None]
    F = float(w["Wd"] @ fd - w["Wd"] @ dom_loss(xs, w))
    return F, w["T"] @ fd


def run(w, arm, seed, hp=(1.0, 0.5), T=40, lr0=0.12, decay=20.0, noise=0.3, attack=None, attacker=4, burst=None,
        local="sgd", adam_lr=None, return_theta=False):
    rng = np.random.default_rng([seed, 1])
    present = rng.random((T, K)) < AV
    drop, frac = rng.random((T, K)) < MD, rng.random((T, K))
    U = np.random.default_rng([seed, 3]).random((T, K))
    if burst is not None:                               # (t0, length, clients): forced absence
        t0, B, cl = burst
        present[t0:t0 + B, cl] = False
    nrng = np.random.default_rng([seed, 5])
    eta_s, beta = (1.0, 0.0) if (arm == "FEDAVG" and hp is None) else hp
    x = np.zeros((L, D))
    buf = np.zeros((L, D))
    F0, _ = F_and_clients(x, w)
    hist_u, marks, blow, Fmax = [], [], False, 0.0
    tgt_dir = np.random.default_rng([seed, 9]).normal(0, 1, (L, D))
    tgt_dir /= np.linalg.norm(tgt_dir)
    for t in range(T):
        lr = lr0 / (1 + t / decay)
        Y, R, low = {}, {}, {}
        for k in range(K):
            if not present[t, k]:
                continue
            if k in WEAK and arm in ("COVER", "SAFE2"):
                st, lo = int(CR * S[k] + U[t, k]), 0
            else:
                st, lo = int(S[k]), (TOPB if k in WEAK else 0)
            if drop[t, k]:
                st = int(frac[t, k] * st)
                if st == 0 or arm == "FEDAVG":
                    continue
            if st == 0:
                continue
            xl = x.copy()
            m = np.zeros((L, D)); v = np.zeros((L, D))
            for s in range(st):
                g = w["Hk"][k][:, None] * (xl - w["opt"][k]) + noise * nrng.normal(0, 1, (L, D))
                if local == "sgd":
                    xl[lo:] -= lr * g[lo:]
                else:                                   # AdamW-style local step (no weight decay), fresh state per round
                    m = .9 * m + .1 * g; v = .999 * v + .001 * g * g
                    mh, vh = m / (1 - .9 ** (s + 1)), v / (1 - .999 ** (s + 1))
                    xl[lo:] -= adam_lr * (mh / (np.sqrt(vh) + 1e-8))[lo:]
            raw = xl - x
            y = -raw / (lr * st)
            if attack is not None and k == attacker:
                if attack == "scale5":
                    y, raw = 5 * y, 5 * raw
                elif attack == "flip":
                    y, raw = -y, -raw
                elif attack == "target":                # push the shared model along a fixed direction, 3x honest norm
                    nh = np.linalg.norm(y[lo:])
                    y = np.zeros_like(y); y[lo:] = -3 * nh * tgt_dir[lo:] / max(np.linalg.norm(tgt_dir[lo:]), 1e-12)
                    raw = -lr * st * y
            Y[k], R[k], low[k] = y, raw, lo
        delta = np.zeros((L, D))
        rep_min2 = 0.0
        for l in range(L):
            ks = [k for k in Y if low[k] <= l]
            if not ks:
                continue
            if arm == "FEDAVG":
                wk = w["n"][ks] / w["n"][ks].sum()
                delta[l] = sum(wi * R[k][l] for wi, k in zip(wk, ks))
            else:
                ys = [Y[k][l] for k in ks]
                nr = np.array([np.linalg.norm(y) for y in ys])
                cap = 2.0 * float(np.median(nr))
                ys = [y * min(1.0, cap / max(ni, 1e-30)) for y, ni in zip(ys, nr)]
                rep_min2 += min(float(np.linalg.norm(y)) ** 2 for y in ys)
                delta[l] = -lr * TAU_EFF * sum(ys) / len(ys)
        nb = beta * buf + delta
        f = 1.0
        if arm == "SAFE2":
            un = eta_s * float(np.linalg.norm(nb))
            ref = float(np.median(hist_u[-5:])) if hist_u else eta_s * lr * TAU_EFF * rep_min2 ** 0.5
            capped = ref > 0 and un > 2 * ref
            if capped:
                f = max((2 * ref) ** 2 / un, ref) / un
            hist_u.append(ref if capped else un)
        buf = f * nb
        x = x + eta_s * buf
        Ft, _ = F_and_clients(x, w)
        Fmax = max(Fmax, Ft) if np.isfinite(Ft) else np.inf
        if t + 1 in MARKS:
            F, pc = F_and_clients(x, w)
            if not np.isfinite(F) or F > 1e8:
                return dict(F=np.inf, pc=np.full(K, np.inf), blow=True, F0=F0, marks=marks, Fmax=np.inf)
            blow |= F > F0
            marks.append((F, pc))
    Fl = np.mean([m[0] for m in marks[-4:]])
    pc = np.mean([m[1] for m in marks[-4:]], 0)
    out = dict(F=float(Fl), pc=pc, blow=bool(blow), F0=F0, Fmax=float(Fmax))
    if return_theta:
        out["x"] = x
        out["tgt_dir"] = tgt_dir
    return out


def tune(wfun, arm, seeds, **kw):
    """Pick (eta_s, beta) from MOM by median F over tuning seeds (world rebuilt per seed)."""
    if arm == "FEDAVG":
        return (1.0, 0.0)
    best = None
    for hp in MOM:
        F = np.median([run(wfun(s), arm, s, hp=hp, **kw)["F"] for s in seeds])
        if best is None or F < best[0]:
            best = (F, hp)
    return best[1]


def compare(wfun, arms, tune_seeds, eval_seeds, hps=None, **kw):
    hps = hps or {a: tune(wfun, a, tune_seeds, **kw) for a in arms}
    res = {a: [run(wfun(s), a, s, hp=hps[a], **kw) for s in eval_seeds] for a in arms}
    return hps, res


def paired(res, a, b, key="F"):
    d = np.array([ra[key] - rb[key] for ra, rb in zip(res[a], res[b])])
    d = d[np.isfinite(d)]
    rel = d / np.array([abs(rb[key]) + 1e-12 for rb, ra in zip(res[b], res[a]) if np.isfinite(ra[key] - rb[key])])
    return dict(n=len(d), med=float(np.median(d)), rel_med=float(np.median(rel)), wins=int((d < 0).sum()))
