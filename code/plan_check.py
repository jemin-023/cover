"""E14-E16: test the ideas in PROJECT_PLAN.md (capped + step-normalised weights) on the small net.

PROJECT_PLAN arms map onto smallnet's methods by choosing the constitution PI:
  A1 FedAvg            = FedAvg-n
  A2 equal weights     = FedAvg-unif, PI uniform
  A3 cap only          = FedAvg-unif, PI = cap_gamma(data shares)
  A4 step-norm only    = FedNova-pi,  PI = data shares
  A5 cap + step-norm   = FedNova-pi,  PI = cap_gamma(data shares)
plus CHORUS under the same three constitutions.

Worlds: S2 = default (client 4 is a unique domain), S1 = IID clients (harmlessness check),
REV = default data but reversed compute (the data-rich client is the weakest device).
"""
import argparse
import numpy as np
import smallnet as sm


def cap_weights(p, gamma):
    """c_i = min(lam p_i, kappa), kappa = gamma/|S|, sum c = 1 (clip-and-redistribute)."""
    p = np.asarray(p, float) / np.sum(p)
    kappa = gamma / len(p)
    c, fixed = p.copy(), np.zeros(len(p), bool)
    for _ in range(len(p)):
        free = ~fixed
        c[free] = p[free] / p[free].sum() * (1 - kappa * fixed.sum())
        over = free & (c > kappa + 1e-15)
        if not over.any():
            break
        fixed |= over
        c[fixed] = kappa
    return c


def check_cap():
    """The plan's three hand-worked examples and its six properties on random vectors."""
    ex = [((0.6, .1, .1, .1, .1), 1.5, (0.3, .175, .175, .175, .175)),
          ((0.75, .125, .125), 1.5, (0.5, .25, .25)),
          ((0.5, .26, .12, .12), 1.2, (0.3, .3, .2, .2))]
    err = max(np.abs(cap_weights(p, g) - np.array(c)).max() for p, g, c in ex)
    rng = np.random.default_rng(0)
    bad = 0
    for _ in range(2000):
        n = rng.integers(1, 8)
        p = rng.dirichlet(np.full(n, 0.5))
        g = 1 + rng.exponential(1.0)
        c = cap_weights(p, g)
        k = g / n
        o = np.argsort(p)
        un = c < k - 1e-12
        ok = (abs(c.sum() - 1) < 1e-9 and c.min() >= -1e-12 and c.max() <= k + 1e-9
              and np.all(np.diff(c[o]) >= -1e-12)                                   # order preserved
              and np.allclose(cap_weights(c, g), c)                                  # idempotent
              and (not (p <= k).all() or np.allclose(c, p))                         # no-op if nobody over
              and (un.sum() < 2 or np.allclose(c[un] / c[un].sum(), p[un] / p[un].sum())))
        bad += not ok
    print(f"cap: worked examples max err {err:.1e}; property violations {bad}/2000; "
          f"gamma=1 -> {cap_weights([.7, .2, .1], 1.0)}")


def run_world(world, seeds, T, arms):
    sm.SPEC = [0.35, 0.35, 0.35, 0.35, 0.8] if world != "S1" else [0.0] * 5
    if world == "REV":
        sm.TAU = sm.TAU[::-1].copy()
        sm.LOWEST = sm.LOWEST[::-1]
        sm.AVAIL = sm.AVAIL[::-1].copy()
        sm.MIDDROP = sm.MIDDROP[::-1].copy()
    pis = {"unif": np.full(sm.K, 1 / sm.K), "data": sm.N_FRAC.copy(), "cap": cap_weights(sm.N_FRAC, 1.5)}
    print(f"\n=== world {world}: TAU={sm.TAU.tolist()} LOWEST={sm.LOWEST} AVAIL={sm.AVAIL.tolist()} "
          f"(T={T}, seeds={seeds}) ===")
    print("data shares", np.round(pis["data"], 3), " cap(1.5)", np.round(pis["cap"], 3))
    print(f"{'arm':22s} {'mean':>6s} {'worst':>6s} {'mixt':>6s} {'xent_u':>7s} {'jitter':>7s}   per-client acc")
    for label, method, pi in arms:
        sm.PI = pis[pi]
        R = []
        for sd in range(seeds):
            hist, _ = sm.e6b(method, sd, T, None)
            acc = np.array([h[1] for h in hist])[-4:]
            xs = np.array([h[2] for h in hist])[-4:]
            pc = acc.mean(0)
            R.append((pc.mean(), pc.min(), pc @ sm.N_FRAC, xs.mean(), xs.mean(1).std(), pc))
        m = lambda i: np.mean([r[i] for r in R])
        sd_w = np.std([r[1] for r in R])
        print(f"{label:22s} {m(0):6.3f} {m(1):6.3f} {m(2):6.3f} {m(3):7.4f} {m(4):7.4f}   ["
              + ", ".join(f"{a:.3f}" for a in np.mean([r[5] for r in R], 0)) + f"]  worst sd {sd_w:.3f}", flush=True)
    sm.PI = pis["unif"]
    cen = np.mean([sm.central_reference(sd) for sd in range(seeds)], 0)
    print(f"{'central-unif oracle':22s} {cen.mean():6.3f} {cen.min():6.3f} {cen @ sm.N_FRAC:6.3f}   ["
          + ", ".join(f"{a:.3f}" for a in cen) + "]")


ARMS = [("A1 FedAvg-n", "FedAvg-n", "data"),
        ("A2 equal", "FedAvg-unif", "unif"),
        ("A3 cap", "FedAvg-unif", "cap"),
        ("A4 stepnorm(data)", "FedNova-pi", "data"),
        ("A5 cap+stepnorm", "FedNova-pi", "cap"),
        ("FedNova-unif", "FedNova-pi", "unif"),
        ("CHORUS pi=unif", "CHORUS", "unif"),
        ("CHORUS pi=cap", "CHORUS", "cap"),
        ("CHORUS pi=data", "CHORUS", "data")]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--world", default="S2")
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--T", type=int, default=200)
    a = ap.parse_args()
    if a.world == "cap":
        check_cap()
    else:
        run_world(a.world, a.seeds, a.T, ARMS)
