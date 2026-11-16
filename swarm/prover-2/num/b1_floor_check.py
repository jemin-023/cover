"""prover-2 numeric sanity check for Claim B.1 (not the Falsifier's independent check).

M0: F_k(θ) = ½θᵀH_kθ − b_kᵀθ, blocks ℓ (lower, D_l) and t (top, D_t), K=5, weak W={3,4}, π uniform.
Heterogeneous KNOWN Hessians with cross-block curvature. Offsets: b_k = H_k θ_k with θ_k ~ N(0, Σ_θ) block-DIAGONAL
(block-separable OPTIMUM offsets), so the gradient offsets b_k are cross-block correlated only through curvature.

Checks, Monte Carlo over N prior draws (seed >= 1000):
 (1) every rule run here has E||∇_ℓF_π(θ̂)||² ≥ r·V_W and E[F_π(θ̂)−F*] ≥ ½ tr(S_π^{-1} Σ_W π_k² Σ^{(k)}_{ℓ|t})
 (2) the oracle posterior-mean rule attains both (equality up to MC error)
 (3) a noisy, implementable Bayes-imputation rule ("CK with known prior") approaches the floor from above
 (4) the OLD separable floor (r = 1) is beaten by (2)/(3) when curvature couples the blocks: the leak is real
 (5) a non-Gaussian unseen-domain model (Thm B.1-U): MC residual of the exact conditional mean equals the formula
"""
import numpy as np

rng = np.random.default_rng(1001)
K, Dl, Dt = 5, 2, 2
D = Dl + Dt
W, S = [3, 4], [0, 1, 2]
pi = np.full(K, 1 / K)
lo, tp = slice(0, Dl), slice(Dl, D)


def rand_pd(c):
    M = rng.normal(size=(D, D))
    H = M @ M.T / D + 0.5 * np.eye(D)
    H[lo, tp] *= c
    H[tp, lo] *= c                     # scale the cross-block curvature
    w = np.linalg.eigvalsh(H)
    assert w.min() > 0
    return H


def experiment(c, N=20000, T=300, sigma=0.5, eta=0.05, a=(4, 4, 4, 2, 2)):
    H = [rand_pd(c) for _ in range(K)]
    Hpi = sum(p * h for p, h in zip(pi, H))
    Hinv = np.linalg.inv(Hpi)
    Spi = Hpi[lo, lo] - Hpi[lo, tp] @ np.linalg.solve(Hpi[tp, tp], Hpi[tp, lo])
    assert np.allclose(np.linalg.inv(Spi), Hinv[lo, lo])
    Sth = np.zeros((D, D))
    Sth[lo, lo] = np.diag([1.0, 0.6])
    Sth[tp, tp] = np.diag([0.8, 0.5])                                       # block-separable optimum offsets
    Sig = [h @ Sth @ h for h in H]                                          # Cov(b_k)
    schur = [s[lo, lo] - s[lo, tp] @ np.linalg.pinv(s[tp, tp]) @ s[tp, lo] for s in Sig]
    VW = sum(pi[k] ** 2 * np.trace(Sig[k][lo, lo]) for k in W)
    res = sum(pi[k] ** 2 * np.trace(schur[k]) for k in W)
    r = res / VW
    floor_grad = res
    floor_loss = 0.5 * sum(pi[k] ** 2 * np.trace(np.linalg.solve(Spi, schur[k])) for k in W)
    old_floor_grad = VW                                                    # separable floor (r = 1)
    # prior draws
    th = [rng.multivariate_normal(np.zeros(D), Sth, size=N) for _ in range(K)]
    b = [t @ h for t, h in zip(th, H)]                                      # rows: b_k = H_k θ_k (H symmetric)
    bpi = sum(p * x for p, x in zip(pi, b))
    thstar = bpi @ Hinv
    Fstar = 0.5 * np.einsum('ni,ij,nj->n', thstar, Hpi, thstar) - np.einsum('ni,ni->n', bpi, thstar)

    def metrics(theta):
        g = theta @ Hpi - bpi
        F = 0.5 * np.einsum('ni,ij,nj->n', theta, Hpi, theta) - np.einsum('ni,ni->n', bpi, theta)
        return (g[:, lo] ** 2).sum(1).mean(), (F - Fstar).mean(), (F - Fstar).std() / np.sqrt(N)

    out = {}
    # (2) oracle posterior mean: E[b_{k,ℓ}|b_{k,t}] = Σ_ℓt Σ_tt^+ b_{k,t}
    bhat = [x.copy() for x in b]
    for k in W:
        Amap = Sig[k][lo, tp] @ np.linalg.pinv(Sig[k][tp, tp])
        bhat[k][:, lo] = b[k][:, tp] @ Amap.T
    out['oracle-Bayes'] = metrics(sum(p * x for p, x in zip(pi, bhat)) @ Hinv)
    # (1) top-only FedNova + heavy ball, full participation, noisy local SGD
    for name, beta, eta_s in [('topFedNova', 0.0, 1.0), ('topFedNova+HB', 0.5, 0.5)]:
        theta = np.zeros((N, D))
        buf = np.zeros((N, D))
        tau_eff = float(pi @ np.array(a))
        for t in range(T):
            reps = {}
            for k in range(K):
                x = theta.copy()
                for s in range(a[k]):
                    g = x @ H[k] - b[k] + sigma * rng.normal(size=(N, D))
                    if k in W:
                        g[:, lo] = 0.0
                    x -= eta * g
                reps[k] = (theta - x) / (eta * a[k])
            delta = np.zeros((N, D))
            for blk, ks in ((lo, S), (tp, list(range(K)))):
                wts = pi[ks] / pi[ks].sum()
                delta[:, blk] = -eta * tau_eff * sum(w * reps[k][:, blk] for w, k in zip(wts, ks))
            buf = beta * buf + delta
            theta = theta + eta_s * buf
        out[name] = metrics(theta)
    # (3) implementable Bayes-imputation from noisy reports: server knows H and the prior covariances; it averages
    # b-estimates from gradient reports at its own query points, imputes weak lower offsets, outputs H_π^{-1} b̂_π.
    for Tq in (5, 50, 500):
        bh = []
        for k in range(K):
            est = b[k] + sigma * rng.normal(size=(N, D)) / np.sqrt(Tq)       # mean of Tq unbiased b-measurements
            if k in W:
                Amap = Sig[k][lo, tp] @ np.linalg.pinv(Sig[k][tp, tp] + sigma ** 2 / Tq * np.eye(Dt))
                est[:, lo] = est[:, tp] @ Amap.T
            bh.append(est)
        out[f'Bayes-impute(T={Tq})'] = metrics(sum(p * x for p, x in zip(pi, bh)) @ Hinv)
    return dict(c=c, r=r, floor_grad=floor_grad, floor_loss=floor_loss, old_floor_grad=old_floor_grad, out=out)


for c in (0.0, 0.5, 1.0):
    e = experiment(c)
    print(f"cross-curvature scale c={c}: r={e['r']:.4f}  floor_grad={e['floor_grad']:.5f}  "
          f"floor_loss={e['floor_loss']:.5f}  old separable floor_grad={e['old_floor_grad']:.5f}")
    for name, (g, f, fse) in e['out'].items():
        ok = (g >= e['floor_grad'] * 0.97) and (f >= e['floor_loss'] * 0.97 - 3 * fse)
        print(f"   {name:22s} E|grad_l|^2={g:.5f} ({g / e['floor_grad']:.3f}x floor)  excess={f:.5f} "
              f"({f / e['floor_loss']:.3f}x floor)  {'OK' if ok else 'VIOLATION?'}  "
              f"{'beats old floor' if g < e['old_floor_grad'] else ''}")

# (5) non-Gaussian unseen-domain model: b_ℓ = (Ā + Δ_d) x + e, Δ_d = s_d * B0 with Rademacher s_d, x Laplace.
print("\nThm B.1-U check (non-Gaussian): ")
N = 400000
Dt5, Dl5 = 3, 2
Abar = rng.normal(size=(Dl5, Dt5)) * 0.3
B0 = rng.normal(size=(Dl5, Dt5))
x = rng.laplace(size=(N, Dt5))
sd = rng.choice([-1.0, 1.0], size=N)
e = rng.standard_t(5, size=(N, Dl5)) * 0.2
z = x @ Abar.T + sd[:, None] * (x @ B0.T) + e
Mx = np.cov(x.T, bias=True) + np.outer(x.mean(0), x.mean(0))
Gam = B0.T @ B0                                           # E[Δᵀ Δ] with Δ = s B0
V = ((z - z.mean(0)) ** 2).sum(1).mean()
formula = np.trace(Gam @ Mx) + 0.2 ** 2 * 5 / 3 * Dl5     # Var t5 = 5/3
mc_resid = ((z - x @ Abar.T) ** 2).sum(1).mean()          # exact conditional mean given x is Ā x
# a flexible nonlinear predictor fitted on half, evaluated on the other half (cannot beat MMSE)
feats = lambda X: np.hstack([X, X ** 2, np.abs(X), X[:, :1] * X[:, 1:], np.ones((len(X), 1))])
F1, F2 = feats(x[: N // 2]), feats(x[N // 2:])
coef, *_ = np.linalg.lstsq(F1, z[: N // 2], rcond=None)
nl_resid = ((z[N // 2:] - F2 @ coef) ** 2).sum(1).mean()
mc_resid2 = ((z[N // 2:] - x[N // 2:] @ Abar.T) ** 2).sum(1).mean()   # MMSE residual on the SAME half
print(f"  r_unseen formula={formula / V:.4f}  MC residual of E[z|x]={mc_resid / V:.4f}  "
      f"nonlinear fit residual={nl_resid / V:.4f} vs MMSE on same half={mc_resid2 / V:.4f}  within-domain residual (Δ known)={(0.04 * 5 / 3 * Dl5) / V:.4f}")
