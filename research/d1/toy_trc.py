"""D1 toy model (numpy, CPU): few-reporter overshoot in COVER, and report-level vs server-level safeguards.

Model (a caricature of the LM8 mechanism, WORKLOG 2026-11-27): L blocks x d coords; client k has quadratic loss
f_k = 1/2 sum_l h_kl |theta_l - c_kl|^2 with noisy gradients. Budgets s = 40/20/10/4/2 local steps; COVER gives weak
clients (k = 3, 4) round(0.7 s) full-depth steps (stochastic rounding, as fedlora.alloc). Availability 1/.9/.8/.6/.5.
FedNova report y_k = -Delta_k / (eta a_k) (per-step mean gradient), server delta = -eta tau_eff sum_k pi_k y_k over the
round's reporters (pi uniform, renormalised), tau_eff = mean steps of the round's reporters (pi-weighted), heavy ball
(eta_s, beta) = (1.0, 0.5). Local runs saturate for the strong client (eta h s >> 1), so a 1-3 step report amplified by
tau_eff overshoots: the step on client k's block is ~ tau_eff eta h (theta - c), unstable if tau_eff eta h > 2.

Arms:
  clip      COVER-clip: per block, cap each report at 2 x the round's median report norm (fedlora.clip_reports).
  rtr       + server robust trust region rtr2-r0 (dc_arms.sg_step logic: ref = median of last 5 stored |u|; accepted norm
            rtr_accept; capped round stores ref; round 0 ref = per-block min clipped report norm, eta-scaled).
  trc       + temporal reference clip (new, D1): per block, cap = 2 x ref_l with ref_l = median(last 5 stored block
            references + this round's median); stored = min(this round's raw median, 2 x ref_l). With >= 3 reporters
            and a calm history it equals the in-round clip; with <= 2 reporters it is no longer vacuous.
  rtr+trc   both.
Metrics per arm over seeds (F = excess pi-loss over its minimum; theta_0 = 3): blow-up (any round with F above F(theta_0)), final F_pi, tail = q95 - median, last-10
oscillation = mean over seeds of std(F_pi over the last 10 rounds). Plus two sanity checks: kappa = inf makes trc == clip
bitwise; full availability (no few-reporter rounds) makes trc ~ clip.
"""
import sys, json
import numpy as np

K, L, D = 5, 6, 8
S = np.array([40, 20, 10, 4, 2]); AV = np.array([1.0, .9, .8, .6, .5]); WEAK = [3, 4]
PI = np.full(K, 1 / K)


def world(rng, hetero=1.0):
    h = np.exp(rng.normal(0, .3, (K, L)))                     # per client, per block curvature
    c = hetero * rng.normal(0, 1, (K, L, D))
    c[WEAK] *= 2.5                                            # weak devices' domains are far from the rest (X-like)
    return h, c


def Fpi(th, h, c):
    """Excess pi-loss F_pi(th) - min F_pi (the minimiser is th*_l = sum_k pi_k h_kl c_kl / sum_k pi_k h_kl)."""
    hw = (PI[:, None] * h)                                    # K x L
    ts = (hw[:, :, None] * c).sum(0) / hw.sum(0)[:, None]
    full = lambda x: float(sum(PI[k] * 0.5 * (h[k][:, None] * (x - c[k]) ** 2).sum() for k in range(K)))
    return full(th) - full(ts)


def run(arm, seed, T=60, eta=0.12, noise=0.3, av=AV, kappa=2.0, hp=(1.0, 0.5)):
    rng = np.random.default_rng(seed)
    h, c = world(rng)
    th = np.full((L, D), 3.0); buf = np.zeros((L, D)); F0 = Fpi(th, h, c)   # start far from the optimum
    hist_u, bref = [], [[] for _ in range(L)]
    Fs = []
    for t in range(T):
        rep = [k for k in range(K) if rng.random() < av[k]]
        U = rng.random(K)
        if not rep:
            Fs.append(Fpi(th, h, c)); continue
        ys, a = {}, {}
        for k in rep:
            ak = int(0.7 * S[k] + U[k]) if k in WEAK else int(S[k])
            ak = max(ak, 1); a[k] = ak
            x = th.copy()
            for _ in range(ak):
                g = h[k][:, None] * (x - c[k]) + noise * rng.normal(0, 1, (L, D))
                x -= eta * g
            ys[k] = (th - x) / (eta * ak)                     # per-step mean gradient (FedNova normalisation)
        w = PI[rep] / PI[rep].sum()
        tau = float(np.dot(w, [a[k] for k in rep]))
        delta = np.zeros((L, D)); rep_min2 = 0.0
        for l in range(L):
            Y = [ys[k][l] for k in rep]
            n = np.array([np.linalg.norm(y) for y in Y])
            med = float(np.median(n))
            cap = kappa * med                                  # in-round clip (all arms)
            if "trc" in arm and np.isfinite(kappa):
                ref = float(np.median(bref[l][-5:] + [med]))
                cap = min(cap, kappa * ref) if bref[l] else cap
                bref[l].append(min(med, kappa * ref))
            Y = [y * min(1.0, cap / max(ni, 1e-30)) for y, ni in zip(Y, n)]
            rep_min2 += min(float(np.linalg.norm(y)) ** 2 for y in Y)
            delta[l] = -eta * tau * sum(wi * y for wi, y in zip(w, Y))
        eta_s, beta = hp
        nb = beta * buf + delta
        un = eta_s * np.linalg.norm(nb); f = 1.0
        if "rtr" in arm:
            ref = float(np.median(hist_u[-5:])) if hist_u else eta_s * eta * tau * rep_min2 ** 0.5
            capped = False
            if ref > 0 and un > 2 * ref:
                f = max((2 * ref) ** 2 / un, ref) / un; capped = True
            hist_u.append(ref if capped else un)
        buf = f * nb; th = th + eta_s * buf
        Fs.append(Fpi(th, h, c))
        if not np.isfinite(Fs[-1]) or Fs[-1] > 1e6:
            Fs += [np.inf] * (T - t - 1); break
    Fs = np.array(Fs)
    return dict(blow=bool((~np.isfinite(Fs)).any() or (Fs > F0).any()), F=float(Fs[-1]),
                osc=float(np.std(Fs[-10:])) if np.isfinite(Fs[-10:]).all() else np.inf, F0=F0)


def summary(arm, seeds, **kw):
    R = [run(arm, s, **kw) for s in seeds]
    F = np.array([r["F"] for r in R]); fin = np.isfinite(F)
    med = float(np.median(F))
    return dict(arm=arm, n=len(R), blow=int(sum(r["blow"] for r in R)), medF=round(med, 4),
                tail=round(float(np.quantile(F, .95) - med), 4) if fin.all() else "inf",
                osc=round(float(np.median([r["osc"] for r in R])), 4), F=F)


if __name__ == "__main__":
    seeds = range(int(sys.argv[1]) if len(sys.argv) > 1 else 0, int(sys.argv[2]) if len(sys.argv) > 2 else 200)
    out = {}
    for eta in (0.08, 0.12, 0.16):
        print(f"== eta {eta} (strong-client saturation eta*h*40 ~ {eta*40:.1f}; 1-step overshoot if tau*eta*h > 2)")
        res = {a: summary(a, seeds, eta=eta) for a in ("clip", "rtr", "trc", "rtr+trc")}
        for a, r in res.items():
            d = r["F"] - res["clip"]["F"]
            dd = d[np.isfinite(d)]
            print(f"  {a:8s} n={r['n']} blow={r['blow']:3d} medF={r['medF']:.4f} tail={r['tail']} osc={r['osc']}"
                  f"  paired dF vs clip: median {np.median(dd):+.4f} wins {(dd < 0).sum()}/{len(dd)}")
        out[eta] = {a: {k: v for k, v in r.items() if k != "F"} for a, r in res.items()}
    print("== sanity 1: kappa=inf, trc vs clip bitwise (eta .12, 20 seeds)")
    eq = all(run("trc", s, kappa=np.inf)["F"] == run("clip", s, kappa=np.inf)["F"] for s in range(20))
    print("  equal:", eq)
    print("== sanity 2: full availability (no few-reporter rounds), eta .12")
    for a in ("clip", "trc"):
        r = summary(a, seeds, eta=0.12, av=np.ones(K))
        print(f"  {a:8s} blow={r['blow']} medF={r['medF']} tail={r['tail']} osc={r['osc']}")
