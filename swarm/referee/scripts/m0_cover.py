"""Referee tool: COVER / top-only FedNova exactly as coded in fedlora.run, on the M0 quadratic model.

F_k(θ) = ½ (θ − θ_k)ᵀ H_k (θ − θ_k), θ = (L blocks × m coords), stochastic gradient = H_k(θ − θ_k) + σ·ξ.
Schedule, step laws, crash truncation, per-block renormalised uniform mean, per-block clip at c·median, τ_eff from
full budgets, heavy ball, η_t = η0/(1+t/decay) all follow code/lm/fedlora.py. Use it to test a draft's bound:
`run(...)` returns F_π(θ_t) − F_π* per round. Exploratory seeds ≥ 1000 only.
"""
import numpy as np

TAU = np.array([40, 20, 10, 4, 2]); P = np.array([1, .9, .8, .6, .5]); Q = np.array([0, .05, .1, .3, .3])
WEAK = (3, 4)


def make_problem(L=4, m=3, top=1, het=1.0, cross=0.0, hetH=0.0, seed=1000, lam=(0.2, 1.0)):
    """het: offset scale; cross: cross-block curvature weight; hetH: client-specific Hessian spread."""
    rng = np.random.default_rng(seed)
    d = L * m
    A = rng.normal(size=(d, d)) * cross / np.sqrt(d)
    base = np.diag(rng.uniform(*lam, size=d)) + A @ A.T
    for l in range(L):                                   # zero cross terms unless `cross` > 0
        for l2 in range(L):
            if l != l2 and cross == 0:
                base[l * m:(l + 1) * m, l2 * m:(l2 + 1) * m] = 0
    H = []
    for _ in range(5):
        B = rng.normal(size=(d, d)) * hetH / np.sqrt(d)
        H.append(base + B @ B.T)
    th = rng.normal(size=(5, d)) * het
    return dict(L=L, m=m, top=top, H=np.array(H), th=th)


def f_pi(pb, theta, pi=None):
    pi = np.full(5, .2) if pi is None else pi
    return sum(pi[k] * 0.5 * (theta - pb["th"][k]) @ pb["H"][k] @ (theta - pb["th"][k]) for k in range(5))


def argmin_pi(pb, pi=None):
    pi = np.full(5, .2) if pi is None else pi
    Hs = sum(pi[k] * pb["H"][k] for k in range(5))
    return np.linalg.solve(Hs, sum(pi[k] * pb["H"][k] @ pb["th"][k] for k in range(5)))


def run(pb, arm="COVER", rho=0.7035458360522266, clip=None, eta_s=1.0, beta=0.5, eta0=0.2, decay=20.0, T=40,
        sigma=0.0, seed=1000, theta0=None):
    L, m, top = pb["L"], pb["m"], pb["top"]
    d = L * m
    low_blk = L - top                                    # weak top-only clients train blocks >= low_blk
    srng = np.random.default_rng(seed)
    present = srng.random((T, 5)) < P
    drop, frac = srng.random((T, 5)) < Q, srng.random((T, 5))
    U = np.random.default_rng([seed, 3]).random((T, 5))
    tau_eff = float(np.full(5, .2) @ TAU)
    theta = np.zeros(d) if theta0 is None else theta0.copy()
    buf = np.zeros(d)
    star = argmin_pi(pb); fstar = f_pi(pb, star)
    out = []
    for t in range(T):
        lr = eta0 / (1 + t / decay)
        reps = {}
        for k in range(5):
            if not present[t, k]:
                continue
            weak = k in WEAK
            s, low = int(TAU[k]), (low_blk if weak else 0)
            if weak and arm == "COVER":
                s, low = int(rho * TAU[k] + U[t, k]), 0
            if s == 0:
                continue
            if drop[t, k]:
                s = int(frac[t, k] * s)
                if s == 0:
                    continue
            mask = np.zeros(d); mask[low * m:] = 1
            x = theta.copy()
            nrng = np.random.default_rng([seed, t, k, 7])
            for _ in range(s):
                g = pb["H"][k] @ (x - pb["th"][k]) + sigma * nrng.normal(size=d)
                x -= lr * g * mask
            reps[k] = (-(x - theta) / (lr * s), low)
        for l in range(L):
            ks = [k for k in reps if reps[k][1] <= l]
            if not ks:
                continue
            ys = [reps[k][0][l * m:(l + 1) * m] for k in ks]
            if clip is not None:
                n = [np.linalg.norm(y) for y in ys]
                cap = clip * float(np.median(n))
                ys = [y * min(1.0, cap / max(nn, 1e-30)) for y, nn in zip(ys, n)]
            delta = -lr * tau_eff * np.mean(ys, axis=0)
            sl = slice(l * m, (l + 1) * m)
            if eta_s == 1.0 and beta == 0.0:
                theta[sl] += delta
            else:
                buf[sl] = beta * buf[sl] + delta
                theta[sl] += eta_s * buf[sl]
        out.append(f_pi(pb, theta) - fstar)
    return np.array(out), theta


if __name__ == "__main__":
    # Smoke test 1 (noiseless, homogeneous H, no cross-block curvature): COVER's limit is NOT argmin F_pi
    # because the renormalised reporter mean weights clients by w̄ ≠ π (algo_check S1).
    pb = make_problem(seed=1000)
    for arm in ("COVER", "FedNova"):
        res = [run(pb, arm, T=400, eta0=0.05, decay=1e9, eta_s=1, beta=0, seed=1000 + i)[0][-50:].mean()
               for i in range(5)]
        print(f"{arm:8s} late excess F_pi - F_pi* (T=400, const lr .05, sigma 0): {np.mean(res):.4e}")
    # Smoke test 2: GPT-2-like regime (T=40, decaying lr, heavy ball (1,.5)) with stiff curvature: stability
    for lam_max in (0.3, 1.0, 2.0):
        pb = make_problem(seed=1001, lam=(0.05, lam_max))
        r = [run(pb, "COVER", seed=1000 + i)[0] for i in range(20)]
        print(f"lam_max {lam_max}: COVER max excess over rounds {max(x.max() for x in r):.3e}, final mean "
              f"{np.mean([x[-1] for x in r]):.3e}")
