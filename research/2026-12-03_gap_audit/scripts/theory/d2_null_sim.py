"""Power check of diagnostic D2 (code/lm/separability.py). kr_predict / loo_lambda / evaluate are copied verbatim
(minus torch) so the statistic is identical. Synthetic 5 domains x 4 shards, x = top offset + half-A noise,
z = lower offset + half-B noise (independent halves, as in D2). Scenarios:
  sep  : Sigma_bt = 0 (block-separable heterogeneity, Thm 7.1s premise TRUE)
  cor  : lower offset = B u + e, top offset = Phi u (+ small iid part), population R^2 in {0.5, 0.8}, latent rank r
Noise level set so the 'noise share of baseline' matches GPT-2 rows (X ~0.2, H ~0.6)."""
import numpy as np
LAMS = [1e-3, 1e-2, 1e-1, 1.0, 10.0]
K, SHARDS = 5, 4

def kr_predict(X, Z, Xh, lam):
    xm, zm = X.mean(0), Z.mean(0)
    Xc, Zc = X - xm, Z - zm
    Kg = Xc @ Xc.T
    s = np.trace(Kg) / len(Kg)
    a = np.linalg.solve(Kg + lam * s * np.eye(len(Kg)), Zc)
    return zm + ((Xh - xm) @ Xc.T) @ a, zm

def loo_lambda(X, Z):
    errs = []
    for lam in LAMS:
        e = 0.0
        for i in range(len(X)):
            m = np.arange(len(X)) != i
            zh, _ = kr_predict(X[m], Z[m], X[i:i + 1], lam)
            e += float(((zh - Z[i:i + 1]) ** 2).sum())
        errs.append(e)
    return LAMS[int(np.argmin(errs))]

def evaluate(X, Z, nu, dom, scheme):
    groups = [[i] for i in range(len(X))] if scheme == "within" else [list(np.where(dom == k)[0]) for k in range(K)]
    num = base = noise = 0.0
    for H in groups:
        m = np.ones(len(X), bool); m[H] = False
        lam = loo_lambda(X[m], Z[m])
        zh, zm = kr_predict(X[m], Z[m], X[H], lam)
        num += float(((zh - Z[H]) ** 2).sum()); base += float(((zm - Z[H]) ** 2).sum()); noise += float(nu[H].sum())
    return num / base, (num - noise) / (base - noise), noise / base

def draw(rng, Dt, Dl, R2, r, sig2, shard2=0.05):
    """Per-coordinate between-domain variance 1 in both blocks. sig2 = per-coordinate noise var of a half-mean."""
    if R2 == 0:
        bt = rng.standard_normal((K, Dt)); bl = rng.standard_normal((K, Dl))
    else:
        Phi = np.linalg.qr(rng.standard_normal((Dt, r)))[0] * np.sqrt(Dt / r)
        Bm = np.linalg.qr(rng.standard_normal((Dl, r)))[0] * np.sqrt(Dl / r)
        u = rng.standard_normal((K, r))
        bt = u @ Phi.T
        bl = np.sqrt(R2) * (u @ Bm.T) + np.sqrt(1 - R2) * rng.standard_normal((K, Dl))
    dom = np.repeat(np.arange(K), SHARDS)
    st = np.sqrt(shard2) * rng.standard_normal((K * SHARDS, Dt))   # shard-level deviation (separable, small)
    sl = np.sqrt(shard2) * rng.standard_normal((K * SHARDS, Dl))
    X = bt[dom] + st + np.sqrt(sig2) * rng.standard_normal((K * SHARDS, Dt))
    Z = bl[dom] + sl + np.sqrt(sig2) * rng.standard_normal((K * SHARDS, Dl))
    nu = np.full(K * SHARDS, sig2 * Dl)
    return X, Z, nu, dom

rng = np.random.default_rng(20261203)
Dt, Dl, REPS = 600, 1500, 60
print(f"Dt={Dt} Dl={Dl} reps={REPS}; between-domain var 1/coord; shard var 0.05/coord")
print("scenario          sig2  | within err  err_sig  noise_share | new err  err_sig")
for name, R2, r in [("sep (Sigma_bt=0)", 0.0, 0), ("cor R2=.5 r=1", 0.5, 1), ("cor R2=.8 r=1", 0.8, 1),
                    ("cor R2=.8 r=3", 0.8, 3), ("cor R2=.8 r=8", 0.8, 8)]:
    for sig2 in (0.3, 1.5):
        res = []
        for _ in range(REPS):
            X, Z, nu, dom = draw(rng, Dt, Dl, R2, r, sig2)
            w = evaluate(X, Z, nu, dom, "within"); n = evaluate(X, Z, nu, dom, "new")
            res.append(w + n[:2])
        a = np.array(res); md = np.median(a, 0)
        q = np.percentile(a, [10, 90], 0)
        print(f"{name:17s} {sig2:4.1f}  | {md[0]:6.3f} [{q[0,0]:.2f},{q[1,0]:.2f}] {md[1]:6.3f}  {md[2]:6.3f}     | {md[3]:6.3f} [{q[0,3]:.2f},{q[1,3]:.2f}] {md[4]:6.3f}")
