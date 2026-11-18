"""falsifier §5.3 numerical falsification of B.1 (prover-2).  Own code; prover-2's num/ not used.  Seeds 2100+.

(a) Thm B.1 (a),(c) + Cor B.1-G: Gaussian M0, deterministic client-specific H_k with cross-block terms, K=5,
    W={3,4}, D_l=D_t=2. Floor r V_W = sum_W pi^2 tr Sigma_{l|t}. Estimators: Bayes (posterior mean), prior-mean
    imputation, top-only FedNova (mean-field fixed point and literal noisy local-SGD run), ridge cross-block map fitted on
    strong clients, tuned linear rules (least squares on train draws, evaluated on test draws, for both metrics),
    quadratic-feature rule, random perturbations of Bayes, Bayes from noisy top reports. Plus a non-Gaussian prior
    (b_l = A tanh(b_t) + e): MMSE floor = sum_W pi^2 tr Sigma_e, linear rules must sit at r_lin > r.
(b) Boundary: random curvature correlated with b (H_{k,tl} = 0.5 tanh(b_{k,l} + nu_k)); B.1's floor (G without H)
    must FAIL for an H-aware rule; Cor B.1-H's floor E inf_x tr Cov(V(x)|G_H) must hold and be attained; variant
    with hidden random H_{k,ll} correlated with b (inf over x matters).
(c) loss units: E[F-F*] >= 1/2 tr(S^{-1} Cov) >= r V_W/(2 lambda_max(S_pi)); tightness instance (Cov rank one along
    the top eigenvector of S_pi); Cor B.1-H loss form floor/(2 L_max).
"""
import numpy as np
from numpy.linalg import solve, inv, eigvalsh, cholesky

K, Dl, Dt = 5, 2, 2
D = Dl + Dt
L, T = slice(0, Dl), slice(Dl, D)
PI = np.full(K, 0.2)
W, S = [3, 4], [0, 1, 2]
OUT = []


def log(s=""):
    print(s, flush=True)
    OUT.append(s)
    open(__file__.replace(".py", ".out"), "w").write("\n".join(OUT) + "\n")


def rand_spd(rng, n, lo, hi):
    Q, _ = np.linalg.qr(rng.standard_normal((n, n)))
    return Q @ np.diag(rng.uniform(lo, hi, n)) @ Q.T


def verdict(name, val, se, floor, tol=3.0):
    ok = val >= floor - tol * se
    log(f"   {name:34s} {val:.5f} +- {se:.5f}  ratio {val / floor:7.4f}  {'OK' if ok else 'VIOLATION'}")
    return ok


def mse(x):
    return x.mean(), x.std(ddof=1) / np.sqrt(len(x))


# ----------------------------------------------------------------------------------------------- (a) + (c)
def part_a(seed, ntr=200000, nte=400000, nonlin=False):
    rng = np.random.default_rng(seed)
    H = np.array([rand_spd(rng, D, 0.5, 2.0) for _ in range(K)])
    Hpi = np.einsum("k,kij->ij", PI, H)
    Spi = Hpi[L, L] - Hpi[L, T] @ solve(Hpi[T, T], Hpi[T, L])
    mu = rng.standard_normal((K, D))
    Sig = np.array([rand_spd(rng, D, 0.2, 1.5) for _ in range(K)])
    A = rng.standard_normal((K, Dl, Dt))           # nonlinear prior map
    Se = np.array([rand_spd(rng, Dl, 0.05, 0.3) for _ in range(K)])

    def draw(n):
        b = np.empty((n, K, D))
        for k in range(K):
            if nonlin:
                bt = mu[k, T] + rng.standard_normal((n, Dt)) @ cholesky(Sig[k][T, T]).T
                bl = mu[k, L] + np.tanh(bt - mu[k, T]) @ A[k].T + rng.standard_normal((n, Dl)) @ cholesky(Se[k]).T
                b[:, k] = np.hstack([bl, bt])
            else:
                b[:, k] = mu[k] + rng.standard_normal((n, D)) @ cholesky(Sig[k]).T
        return b

    def post_Sl(b):                                  # E[S_l | G]
        out = np.zeros((len(b), Dl))
        for k in W:
            if nonlin:
                m = mu[k, L] + np.tanh(b[:, k, T] - mu[k, T]) @ A[k].T
            else:
                m = mu[k, L] + (b[:, k, T] - mu[k, T]) @ solve(Sig[k][T, T], Sig[k][T, L])
            out += PI[k] * m
        return out

    if nonlin:
        Ccond = sum(PI[k] ** 2 * Se[k] for k in W)
        Cprior = None
    else:
        Ccond = sum(PI[k] ** 2 * (Sig[k][L, L] - Sig[k][L, T] @ solve(Sig[k][T, T], Sig[k][T, L])) for k in W)
    floor_g = np.trace(Ccond)
    floor_l = 0.5 * np.trace(solve(Spi, Ccond))
    lmax = eigvalsh(Spi).max()
    btr, bte = draw(ntr), draw(nte)
    VW = (np.einsum("k,nkd->nd", PI[W], bte[:, W, L]).var(0)).sum()
    log(f"(a) seed {seed} {'NON-GAUSSIAN tanh prior' if nonlin else 'Gaussian prior'}: V_W={VW:.5f} r={floor_g / VW:.4f} "
        f"floor_grad={floor_g:.5f} floor_loss(Schur)={floor_l:.5f} weak loss floor rV_W/(2lmax S)={floor_g / (2 * lmax):.5f}"
        f"  lmax(S_pi)={lmax:.3f} <= lmax(H_ll)={eigvalsh(Hpi[L, L]).max():.3f}")

    def metrics(b, th):
        bpi = np.einsum("k,nkd->nd", PI, b)
        g = th @ Hpi - bpi                            # grad F_pi(th) (Hpi symmetric)
        gl = (g[:, L] ** 2).sum(1)
        exc = 0.5 * np.einsum("ni,ij,nj->n", g, inv(Hpi), g)
        return gl, exc

    def obs(b):                                      # everything G contains (Xi aside)
        return np.hstack([b[:, S].reshape(len(b), -1), b[:, W][:, :, T].reshape(len(b), -1)])

    def from_Shat(b, Shat):
        bt = np.einsum("k,nkd->nd", PI, b).copy()
        bt[:, L] = np.einsum("k,nkd->nd", PI[S], b[:, S, L]) + Shat
        return bt @ inv(Hpi)

    ests = {}
    ests["Bayes posterior mean"] = from_Shat(bte, post_Sl(bte))
    ests["prior-mean imputation"] = from_Shat(bte, np.tile(PI[W] @ mu[W][:, L] if not nonlin else PI[W] @ mu[W][:, L],
                                                             (nte, 1)))
    # top-only FedNova mean-field fixed point: lower block from strong clients only (renormalised), top block all
    Hs = np.einsum("k,kij->ij", PI[S] / PI[S].sum(), H[S])
    M = np.vstack([Hs[L], Hpi[T]])
    rhs = np.hstack([np.einsum("k,nkd->nd", PI[S] / PI[S].sum(), bte[:, S, L]), np.einsum("k,nkd->nd", PI, bte[:, :, T])])
    ests["top-only FedNova fixed point"] = solve(M, rhs.T).T
    # ridge cross-block map on the 3 strong clients (per draw, pooled, intercept), applied to weak top offsets
    for lam in (0.1, 1.0, 10.0):
        Xs = bte[:, S, T]; Ys = bte[:, S, L]
        xm, ym = Xs.mean(1, keepdims=True), Ys.mean(1, keepdims=True)
        Xc, Yc = Xs - xm, Ys - ym
        G = np.einsum("nki,nkj->nij", Xc, Xc) + lam * np.eye(Dt)
        B = solve(G, np.einsum("nki,nkj->nij", Xc, Yc))          # (n, Dt, Dl)
        Shat = sum(PI[k] * (ym[:, 0] + np.einsum("ni,nij->nj", bte[:, k, T] - xm[:, 0], B)) for k in W)
        ests[f"ridge map from strong (lam={lam})"] = from_Shat(bte, Shat)
    # tuned linear rules: theta = [y,1] C, fitted on train draws
    Ytr, Yte = obs(btr), obs(bte)
    Ytr1, Yte1 = np.hstack([Ytr, np.ones((ntr, 1))]), np.hstack([Yte, np.ones((nte, 1))])
    thstar_tr = np.einsum("k,nkd->nd", PI, btr) @ inv(Hpi)
    Cl = np.linalg.lstsq(Ytr1, thstar_tr, rcond=None)[0]       # loss-optimal linear (regression of theta*)
    ests["tuned linear (loss LS)"] = Yte1 @ Cl
    # gradient-optimal linear: minimise ||(H theta - b)_l||^2 ; target for (H theta)_l is b_pi,l ; theta_t free -> use
    # least squares on [Hpi]_l rows: z = (H theta)_l regression of b_pi,l on y, then theta = Hpi^{-1}(z, b_pi,t)
    zl = np.linalg.lstsq(Ytr1, np.einsum("k,nkd->nd", PI, btr)[:, L], rcond=None)[0]
    bt = np.einsum("k,nkd->nd", PI, bte).copy(); bt[:, L] = Yte1 @ zl
    ests["tuned linear (grad LS)"] = bt @ inv(Hpi)
    # quadratic features
    def quad(Y):
        Yt = Y[:, -2 * Dt:]                            # weak top offsets
        f = [Y, np.ones((len(Y), 1)), Yt ** 2, np.tanh(Yt)]
        f += [Yt[:, i:i + 1] * Yt[:, j:j + 1] for i in range(Yt.shape[1]) for j in range(i + 1, Yt.shape[1])]
        return np.hstack(f)
    Cq = np.linalg.lstsq(quad(Ytr), thstar_tr, rcond=None)[0]
    ests["quadratic+tanh features (loss LS)"] = quad(Yte) @ Cq
    # random perturbations of Bayes by linear maps of y
    for j in range(3):
        P = 0.02 * rng.standard_normal((Yte1.shape[1], D))
        ests[f"Bayes + random linear perturb #{j}"] = ests["Bayes posterior mean"] + Yte1 @ P
    # Bayes from NOISY top reports of weak clients (one noisy gradient query at theta=0, noise var s2 per coord)
    if not nonlin:
        for s2 in (1.0, 0.1, 0.01):
            bn = bte.copy()
            Shat = np.zeros((nte, Dl))
            for k in W:
                yk = bte[:, k, T] + np.sqrt(s2) * rng.standard_normal((nte, Dt))   # observed top offset + noise
                Stt = Sig[k][T, T] + s2 * np.eye(Dt)
                Shat += PI[k] * (mu[k, L] + (yk - mu[k, T]) @ solve(Stt, Sig[k][T, L]))
                bn[:, k, T] = yk
            # server knows b_t only noisily -> top block of theta also imputed with noisy value
            bt2 = np.einsum("k,nkd->nd", PI, bn); bt2[:, L] = np.einsum("k,nkd->nd", PI[S], bte[:, S, L]) + Shat
            ests[f"Bayes from noisy top reports s2={s2}"] = bt2 @ inv(Hpi)
    # literal top-only FedNova local SGD (noisy), 300 rounds, 5 local steps, from 0, on 20000 test draws
    n = 20000; bb = bte[:n]; th = np.zeros((n, D)); lr = 0.05
    rngs = np.random.default_rng(seed + 7)
    for t in range(300):
        dirs = np.zeros((n, D)); wsum = np.zeros(D)
        for k in range(K):
            x = th.copy()
            mask = np.ones(D); mask[L] = 0.0 if k in W else 1.0
            for _ in range(5):
                g = x @ H[k] - bb[:, k] + 0.3 * rngs.standard_normal((n, D))
                x = x - lr * mask * g
            dirs += PI[k] * mask * (th - x) / (lr * 5)
            wsum += PI[k] * mask
        th = th - lr * 5 * dirs / wsum
    gl, ex = metrics(bb, th)
    lit = (gl, ex)
    ok = True
    log("  gradient units  E||grad_l F_pi||^2  vs floor r V_W")
    for nm, th in ests.items():
        gl, _ = metrics(bte, th)
        ok &= verdict(nm, *mse(gl), floor_g)
    ok &= verdict("top-only FedNova literal SGD (T=300)", *mse(lit[0]), floor_g)
    log("  loss units  E[F-F*]  vs Schur floor 1/2 tr(S^-1 Cov)   [and weak floor rV/(2 lmax)]")
    for nm, th in ests.items():
        _, ex = metrics(bte, th)
        ok &= verdict(nm, *mse(ex), floor_l)
        ok &= mse(ex)[0] >= floor_g / (2 * lmax) - 3 * mse(ex)[1]
    ok &= verdict("top-only FedNova literal SGD (T=300)", *mse(lit[1]), floor_l)
    gB, eB = metrics(bte, ests["Bayes posterior mean"])
    att_g = abs(mse(gB)[0] - floor_g) <= 3 * mse(gB)[1]
    att_l = abs(mse(eB)[0] - floor_l) <= 3 * mse(eB)[1]
    log(f"  attainment by Bayes (|val-floor| <= 3 SE): grad {att_g}, loss {att_l}")
    if nonlin:
        gT, _ = metrics(bte, ests["tuned linear (grad LS)"])
        log(f"  non-Gaussian: tuned-linear/floor = {mse(gT)[0] / floor_g:.3f} (expected > 1: r_lin > r)")
    return ok and att_g and att_l


def part_c_tight(seed, n=400000):
    """Cov(S_l|G) rank one along the top eigenvector of S_pi: weak floor rV/(2 lmax) should be attained."""
    rng = np.random.default_rng(seed)
    H = np.array([rand_spd(rng, D, 0.5, 2.0) for _ in range(K)])
    Hpi = np.einsum("k,kij->ij", PI, H)
    Spi = Hpi[L, L] - Hpi[L, T] @ solve(Hpi[T, T], Hpi[T, L])
    ev, U = np.linalg.eigh(Spi); u = U[:, -1]
    # weak lower offsets = u * z_k, z_k ~ N(0,1) independent of everything; all else deterministic 0
    b = np.zeros((n, K, D))
    for k in W:
        b[:, k, L] = rng.standard_normal((n, 1)) * u
    for k in S:
        b[:, k] = rng.standard_normal((n, D))
    bpi = np.einsum("k,nkd->nd", PI, b)
    bt = bpi.copy(); bt[:, L] = np.einsum("k,nkd->nd", PI[S], b[:, S, L])        # posterior mean of S_l is 0
    th = bt @ inv(Hpi)
    g = th @ Hpi - bpi
    ex = 0.5 * np.einsum("ni,ij,nj->n", g, inv(Hpi), g)
    rV = sum(PI[k] ** 2 for k in W)
    m, se = mse(ex)
    log(f"(c) tightness of 1/(2 lmax S_pi), seed {seed}: Bayes excess {m:.5f} +- {se:.5f}, rV/(2 lmax)={rV / (2 * ev[-1]):.5f}, "
        f"rV/(2 lmin)={rV / (2 * ev[0]):.5f} (a larger constant would be violated), "
        f"rV/(2 lmax H_ll)={rV / (2 * eigvalsh(Hpi[L, L]).max()):.5f}")
    tight = abs(m - rV / (2 * ev[-1])) <= 3 * se
    log(f"   attained (3 SE): {tight};  1/(2 lmin) bound violated as expected: {m < rV / (2 * ev[0])}")
    return tight


# ----------------------------------------------------------------------------------------------- (b)
def part_b(seed, n=400000, s_nu=0.5, hidden_Hll=False):
    """scalar blocks (D_l = D_t = 1). b_k ~ N(0, I2) iid; H_k = [[Hll_k, h_k],[h_k, 1]], h_k = 0.5 tanh(b_{k,l}+nu_k),
    nu_k ~ N(0, s_nu^2). hidden_Hll: Hll_k = 1 + 0.3 tanh(b_{k,l}) (random, correlated with b, NOT visible to the
    top-only server); else Hll_k = 1. All clients follow the same law; strong clients' H and b are visible."""
    rng = np.random.default_rng(seed)
    b = rng.standard_normal((n, K, 2))           # [:, :, 0] = lower, [:, :, 1] = top
    nu = s_nu * rng.standard_normal((n, K))
    h = 0.5 * np.tanh(b[:, :, 0] + nu)
    Hll = 1 + 0.3 * np.tanh(b[:, :, 0]) if hidden_Hll else np.ones((n, K))
    Hpi = np.zeros((n, 2, 2))
    Hpi[:, 0, 0] = Hll @ PI; Hpi[:, 0, 1] = Hpi[:, 1, 0] = h @ PI; Hpi[:, 1, 1] = 1.0
    bpi = np.einsum("k,nkd->nd", PI, b)
    Lmax = np.linalg.eigvalsh(Hpi).max()          # smallest valid a.s. bound (empirical sup): strongest test
    # what a top-only server sees from weak k with two noiseless queries theta=(1,0) and (0,0): h_k and b_{k,t}
    rep1 = h[:, W] * 1.0 + 1.0 * 0 - b[:, W, 1]
    rep0 = -b[:, W, 1]
    h_seen = rep1 - rep0
    z = np.arctanh(2 * h_seen)                    # = b_l + nu
    # posterior of b_l given z: N(z/(1+s2), s2/(1+s2))
    s2 = s_nu ** 2
    pm, pv = z / (1 + s2), s2 / (1 + s2)
    # Gauss-Hermite moments of (Hll, b_l) | z for each weak client
    gx, gw = np.polynomial.hermite_e.hermegauss(40); gw = gw / gw.sum()
    bl_nodes = pm[..., None] + np.sqrt(pv) * gx          # (n, |W|, 40)
    Hn = 1 + 0.3 * np.tanh(bl_nodes) if hidden_Hll else np.ones_like(bl_nodes)
    EH = (Hn * gw).sum(-1); Eb = (bl_nodes * gw).sum(-1)
    VH = ((Hn - EH[..., None]) ** 2 * gw).sum(-1); Vb = pv * np.ones_like(Eb)
    CHb = ((Hn - EH[..., None]) * (bl_nodes - Eb[..., None]) * gw).sum(-1)
    p2 = PI[W] ** 2
    # Cov(V(x)|G_H) = sum_W pi^2 (x^2 VH - 2x CHb + Vb); inf over x per draw
    a2, a1, a0 = (VH * p2).sum(1), (CHb * p2).sum(1), (Vb * p2).sum(1)
    xstar = np.where(a2 > 1e-14, a1 / np.maximum(a2, 1e-14), 0.0)
    floorH_draw = a0 - a2 * xstar ** 2
    floorH = floorH_draw.mean()
    floorB1 = sum(PI[k] ** 2 for k in W) * 1.0            # B.1 with G (no H): r = 1, V_W = sum pi^2 Var(b_l) = 0.08
    log(f"(b) seed {seed} random curvature correlated with b: s_nu={s_nu} hidden_Hll={hidden_Hll}: "
        f"B.1 floor (G without H) = {floorB1:.5f}; Cor B.1-H floor E inf_x trCov(V(x)|G_H) = {floorH:.5f}; L_max={Lmax:.3f}")

    def metrics(th):
        g = np.einsum("nij,nj->ni", Hpi, th) - bpi
        ex = 0.5 * np.einsum("ni,ni->n", g, solve(Hpi, g[..., None])[..., 0])
        return g[:, 0] ** 2, ex

    # known parts of grad_l = sum_S pi (Hll th_l + h th_t - b_l) + sum_W pi (h th_t) + sum_W pi (Hll th_l - b_l)
    known_ll = Hll[:, S] @ PI[S]; known_h = h @ PI; known_bl = b[:, S, 0] @ PI[S]
    ests = {}
    # H-aware Bayes (Cor B.1-H attainer): th_l = x*, th_t such that E[grad_l | G_H] = 0, and top grad = 0 if possible
    mW = ((EH * xstar[:, None] - Eb) * PI[W]).sum(1)
    xl = xstar
    tht = -(known_ll * xl - known_bl + mW) / known_h
    ests["H-aware Bayes (Cor B.1-H attainer)"] = np.stack([xl, tht], 1)
    # H-aware plug-in: impute b_l by posterior mean, Hll by posterior mean, solve the full system
    bimp = bpi.copy(); bimp[:, 0] = known_bl + (Eb * PI[W]).sum(1)
    Himp = Hpi.copy(); Himp[:, 0, 0] = known_ll + (EH * PI[W]).sum(1)
    ests["H-aware plug-in solve"] = solve(Himp, bimp[..., None])[..., 0]
    # B.1's Bayes rule, ignoring the curvature information (imputes b_l by prior mean 0)
    b0 = bpi.copy(); b0[:, 0] = known_bl
    ests["curvature-blind Bayes (B.1 rule)"] = solve(Himp, b0[..., None])[..., 0]
    # top-only FedNova fixed point: lower eq from strong clients, top eq from all
    Ms = np.zeros((n, 2, 2)); Ms[:, 0, 0] = Hll[:, S] @ (PI[S] / 0.6); Ms[:, 0, 1] = h[:, S] @ (PI[S] / 0.6)
    Ms[:, 1] = Hpi[:, 1]
    rs = np.stack([b[:, S, 0] @ (PI[S] / 0.6), bpi[:, 1]], 1)
    ests["top-only FedNova fixed point"] = solve(Ms, rs[..., None])[..., 0]
    ok = True
    gB, eB = metrics(ests["H-aware Bayes (Cor B.1-H attainer)"])
    log("  gradient units vs Cor B.1-H floor")
    for nm, th in ests.items():
        gl, ex = metrics(th)
        ok &= verdict(nm, *mse(gl), floorH)
    log("  loss units vs Cor B.1-H loss floor floorH/(2 L_max)")
    for nm, th in ests.items():
        gl, ex = metrics(th)
        ok &= verdict(nm, *mse(ex), floorH / (2 * Lmax))
    att = abs(mse(gB)[0] - floorH) <= 3 * mse(gB)[1]
    beats = mse(gB)[0] < floorB1 - 3 * mse(gB)[1]
    log(f"  Cor B.1-H floor attained by H-aware Bayes: {att};  B.1 floor (computed without H) BEATEN by it: {beats} "
        f"(statement says Thm B.1 fails without A1 -> expected True)")
    return ok and att, beats


if __name__ == "__main__":
    res = {}
    for sd in (2101, 2102, 2103):
        res[f"a_gauss_{sd}"] = part_a(sd)
    res["a_nonlin_2104"] = part_a(2104, nonlin=True)
    res["c_tight_2105"] = part_c_tight(2105)
    res["c_tight_2106"] = part_c_tight(2106)
    for sd, snu, hid in ((2107, 0.5, False), (2108, 1.0, False), (2109, 0.5, True), (2110, 0.2, True)):
        okH, beats = part_b(sd, s_nu=snu, hidden_Hll=hid)
        res[f"b_corH_{sd}"] = okH
        res[f"b_B1fails_{sd}"] = beats
    log("SUMMARY " + " ".join(f"{k}={'PASS' if v else 'FAIL'}" for k, v in res.items()))
