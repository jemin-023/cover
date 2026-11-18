"""prover-1 C.5-CONV core: exact random-linear-system machinery for the memory family M(gamma, w) and COVER,
in the 1-D model of M0 (d = 1, client k: F_k = (h_k/2)(theta - theta_k)^2, x_k = eta h_k), GPT-2 participation law
(law.py, COVER arm: weak clients full depth with floor(rho s + u) steps, crash truncation; skipped if a = 0).

State z = (e_t, e_{t-1}, u_1..u_K), e = theta - theta*, u_k = eta_s * tau_eff * pi_k * eta * g_k (client k's memory in
server-step units). Round: draws (chi_k, a_k) independent over k (law.configs). Report of k (if chi_k): eta*y_k =
f_k(a)*(e + delta_k) + eta*n_k, f_k(a) = phi_a(x_k) = (1-(1-x_k)^a)/a (FedNova) or psi_a(x_k)/Ebar_k (expected-step
normalisation, psi_a = a*phi_a, Ebar_k = E[a | report]); delta_k = theta* - theta_k.
  plain memory  M(gamma):  u_k <- (1-xi_k) u_k + xi_k c_k(a)(e+delta_k) [+ noise], xi_k = chi_k gamma_k(a), S = sum_k u_k(new)
  VR (FedVARP form, w):     S = sum_k [u_k + chi_k (w_k/pi_k)(c_k(a)(e+delta_k) - u_k)] (old u), then memory update as above
  COVER:                    S = sum_{k in R} (pi_k/pi(R)) eta_s tau_eff f_k(a)(e+delta_k)          (no memory)
  server:                   e_{t+1} = (1+beta) e_t - beta e_{t-1} - S   (empty R: no step; never happens, client 0 p=1)
c_k(a) = eta_s tau_eff pi_k f_k(a). Everything is exact (no simulation) except the MC excursion helper."""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from law import K, PI, TAU, TAU_EFF, configs, step_law  # noqa: E402

LAW_CACHE = {}


def law_arrays(arm="COVER", clients=tuple(range(K))):
    """All configurations: P (n_conf,), CHI (n_conf,K) in {0,1}, A (n_conf,K) steps (0 if absent)."""
    key = (arm, tuple(clients))
    if key not in LAW_CACHE:
        P, CHI, A = [], [], []
        for p, rep in configs(arm, clients):
            P.append(p)
            CHI.append([1.0 if k in rep else 0.0 for k in range(K)])
            A.append([rep.get(k, 0) for k in range(K)])
        LAW_CACHE[key] = (np.array(P), np.array(CHI), np.array(A, dtype=float))
    return LAW_CACHE[key]


def p_rep(arm="COVER"):
    return np.array([sum(step_law(k, arm).values()) for k in range(K)])


def e_rep(fn, arm="COVER"):
    """E[fn(k, a) | client k reports] for each k."""
    out = np.zeros(K)
    for k in range(K):
        law = step_law(k, arm)
        z = sum(law.values())
        out[k] = sum(p * fn(k, a) for a, p in law.items()) / z
    return out


def phi(a, x):
    a = np.asarray(a, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.where(a > 0, (1 - (1 - x) ** a) / np.where(a > 0, a, 1), 0.0)
    return r


def fvals(A, X, norm="nova", arm="COVER"):
    """f_k(a) per config (n_conf,K); X = per-client x_k (K,)."""
    F = phi(A, X[None, :])
    if norm == "es":
        Ebar = e_rep(lambda k, a: a, arm)
        F = F * A / Ebar[None, :]
    return F


def gamma_fn(kind, r=None):
    if kind == "one":
        return lambda a: np.where(a > 0, 1.0, 0.0)
    if kind == "kalman":           # a/(a+r)
        return lambda a: np.where(a > 0, a / (a + r), 0.0)
    if kind == "const":
        return lambda a: np.where(a > 0, r, 0.0)
    raise ValueError(kind)


def build(method, X, eta_s, beta, norm="nova", gamma=("one", None), vr_w=None, arm="COVER", clients=tuple(range(K))):
    """Return P (n_conf,), Amat (n_conf,n,n), Bvec (n_conf,n) [coefficient of the heterogeneity forcing], Nvec
    (n_conf,n,K) [coefficient of eta*n_k], for the augmented state z = (e, e_prev, u_1..u_K)."""
    P, CHI, A = law_arrays(arm, clients)
    nconf = len(P)
    n = K + 2
    F = fvals(A, X, norm, arm) * CHI                               # f_k(a), 0 if absent
    C = eta_s * TAU_EFF * PI[None, :] * F                          # c_k(a)
    Nc = eta_s * TAU_EFF * PI[None, :] * CHI                       # coefficient of eta*n_k in c-units
    Am = np.zeros((nconf, n, n)); Bv = np.zeros((nconf, n)); Nv = np.zeros((nconf, n, K))
    Am[:, 1, 0] = 1.0
    Am[:, 0, 1] = -beta
    if method == "cover":
        piR = (CHI * PI[None, :]).sum(1)
        piR = np.where(piR > 0, piR, np.inf)
        W = 1.0 / piR                                              # S = sum_R c_k(a)(e+delta)/pi(R)
        Am[:, 0, 0] = 1 + beta - W * C.sum(1)
        Bv[:, 0] = 0.0                                              # filled by caller via Cdelta
        return P, Am, C * W[:, None], Nc * W[:, None], "cover"
    g = gamma_fn(*gamma)
    XI = g(A) * CHI                                                 # xi_k = chi_k gamma(a)
    if method == "mem":
        # u' = (1-xi)u + xi c (e+delta) + xi Nc*eta n ; S = sum u'
        for k in range(K):
            Am[:, 2 + k, 2 + k] = 1 - XI[:, k]
            Am[:, 2 + k, 0] = XI[:, k] * C[:, k]
            Am[:, 0, 2 + k] = -(1 - XI[:, k])
        Am[:, 0, 0] = 1 + beta - (XI * C).sum(1)
        Bcoef = XI * C                      # forcing coefficient (per client, multiplies delta_k), for u_k rows and -e row
        Ncoef = XI * Nc
        return P, Am, Bcoef, Ncoef, "mem"
    if method == "vr":
        Wr = vr_w / PI                                              # w_k/pi_k
        for k in range(K):
            Am[:, 2 + k, 2 + k] = 1 - XI[:, k]
            Am[:, 2 + k, 0] = XI[:, k] * C[:, k]
            Am[:, 0, 2 + k] = -(1 - CHI[:, k] * Wr[k])
        Am[:, 0, 0] = 1 + beta - (CHI * Wr[None, :] * C).sum(1)
        return P, Am, (XI * C, CHI * Wr[None, :] * C), (XI * Nc, CHI * Wr[None, :] * Nc), "vr"
    raise ValueError(method)


def forcing(kind, Bcoef, Ncoef, delta, noisevar_fn, X, A):
    """Per-config forcing vector b (n_conf, n) from heterogeneity delta (K,), and per-config noise covariance
    Q (n_conf, n, n) from report noise eta*n_k with variance eta^2 sigma^2 * sum_{i<a}(1-x)^{2i}/a^2 (noisevar_fn)."""
    nconf = Bcoef[0].shape[0] if kind == "vr" else Bcoef.shape[0]
    n = K + 2
    b = np.zeros((nconf, n))
    nv = noisevar_fn(A, X)                                          # (n_conf,K) variance of eta*n_k
    Q = np.zeros((nconf, n, n))
    if kind == "cover":
        b[:, 0] = -(Bcoef * delta[None, :]).sum(1)
        Q[:, 0, 0] = (Ncoef ** 2 * nv).sum(1)
        return b, Q
    if kind == "mem":
        for k in range(K):
            b[:, 2 + k] = Bcoef[:, k] * delta[k]
        b[:, 0] = -(Bcoef * delta[None, :]).sum(1)
        # noise vector: u_k row gets Ncoef_k * eta n_k ; e row gets -sum_k Ncoef_k eta n_k
        for k in range(K):
            v = np.zeros((nconf, n)); v[:, 2 + k] = Ncoef[:, k]; v[:, 0] = -Ncoef[:, k]
            Q += np.einsum('ci,cj->cij', v, v) * nv[:, k][:, None, None]
        return b, Q
    if kind == "vr":
        Bm, Bs = Bcoef; Nm, Ns = Ncoef
        for k in range(K):
            b[:, 2 + k] = Bm[:, k] * delta[k]
        b[:, 0] = -(Bs * delta[None, :]).sum(1)
        for k in range(K):
            v = np.zeros((nconf, n)); v[:, 2 + k] = Nm[:, k]; v[:, 0] = -Ns[:, k]
            Q += np.einsum('ci,cj->cij', v, v) * nv[:, k][:, None, None]
        return b, Q


def second_moment_op(P, Am):
    n = Am.shape[1]
    Af = Am.reshape(len(P), n * n)
    G = (Af * P[:, None]).T @ Af                                       # G[(i,j),(k,l)] = sum_c p A_ij A_kl
    L = G.reshape(n, n, n, n).transpose(0, 2, 1, 3).reshape(n * n, n * n)   # X' = E[A X A^T], vec row-major
    return L


def radii(P, Am, kind):
    n = Am.shape[1]
    if kind == "cover":                 # only (e, e_prev) are live
        Am = Am[:, :2, :2]
    Ebar = np.einsum('c,cij->ij', P, Am)
    rm = max(abs(np.linalg.eigvals(Ebar)))
    L = second_moment_op(P, Am)
    rs = max(abs(np.linalg.eigvals(L)))
    return rm, rs


def threshold(method, X, beta, which="ms", hi=4.0, tol=1e-3, **kw):
    """Largest eta_s in (0, hi] such that the system is (mean or MS) stable on (0, eta_s]; scans a grid first to detect
    non-monotonicity, then bisects the first crossing."""
    grid = np.linspace(hi / 200, hi, 200)
    idx = 0 if which == "mean" else 1
    first_bad = None
    for es in grid:
        P, Am, *_rest = build(method, X, es, beta, **kw)
        kind = _rest[-1]
        if radii(P, Am, kind)[idx] >= 1:
            first_bad = es; break
    if first_bad is None:
        return hi, False
    lo_, hi_ = first_bad - hi / 200, first_bad
    while hi_ - lo_ > tol:
        mid = 0.5 * (lo_ + hi_)
        P, Am, *_rest = build(method, X, mid, beta, **kw)
        if radii(P, Am, _rest[-1])[idx] >= 1:
            hi_ = mid
        else:
            lo_ = mid
    return lo_, True


def noisevar_m0(sigma2, eta):
    """variance of eta*n_k for an a-step run with additive noise: eta^2 sigma^2 sum_{i<a}(1-x)^{2i} / a^2."""
    def f(A, X):
        out = np.zeros_like(A)
        for k in range(K):
            a = A[:, k]; x = X[k]
            s = np.where(a > 0, (1 - (1 - x) ** (2 * a)) / (1 - (1 - x) ** 2) if x != 0 else a, 0.0)
            out[:, k] = np.where(a > 0, eta ** 2 * sigma2 * s / np.where(a > 0, a, 1) ** 2, 0.0)
        return out
    return f


def moments_T(method, X_of_t, eta_of_t, eta_s, beta, delta, sigma2, T, init="zero", e0=1.0, **kw):
    """Exact first and second moments of z_t over T rounds with time-varying x_k(t) = eta_t h_k. Returns E[e_T^2] and the
    full trajectory of E[e_t^2]. init: memory 'zero' or 'fp' (u_k = expected fixed-point coefficient times e0)."""
    n = K + 2
    m = np.zeros(n); m[0] = e0; m[1] = e0
    X2 = np.outer(m, m)
    traj = []
    for t in range(T):
        X = X_of_t(t)
        P, Am, Bc, Nc, kind = build(method, X, eta_s, beta, **kw)
        _, _, A = law_arrays(kw.get("arm", "COVER"), kw.get("clients", tuple(range(K))))
        b, Q = forcing(kind, Bc, Nc, delta, noisevar_m0(sigma2, eta_of_t(t)), X, A)
        if t == 0 and init == "fp" and kind != "cover":
            # memory initialised as if every client had reported at theta_0 with its mean report (deterministic)
            _, CHI, A2 = law_arrays()
            F = fvals(A2, X, kw.get("norm", "nova"))
            Pr = law_arrays()[0]
            for k in range(K):
                rep = CHI[:, k] > 0
                fbar = (Pr[rep] * F[rep, k]).sum() / Pr[rep].sum()
                m[2 + k] = eta_s * TAU_EFF * PI[k] * fbar * (e0 + delta[k])
            X2 = np.outer(m, m)
        Am_ = Am
        Ebar = np.einsum('c,cij->ij', P, Am_)
        bbar = P @ b
        AXA = np.einsum('c,cij,jk,clk->il', P, Am_, X2, Am_)
        cross = np.einsum('c,cij,j,ck->ik', P, Am_, m, b)
        X2 = AXA + cross + cross.T + np.einsum('c,ci,cj->ij', P, b, b) + np.einsum('c,cij->ij', P, Q)
        m = Ebar @ m + bbar
        traj.append(X2[0, 0])
    return X2[0, 0], m[0], np.array(traj)


def stationary(method, X, eta, eta_s, beta, delta, sigma2, **kw):
    """Exact stationary mean and second moment of e (frozen eta). Returns (E e, E e^2) or (nan, nan) if MS-unstable."""
    n = K + 2
    P, Am, Bc, Nc, kind = build(method, X, eta_s, beta, **kw)
    _, _, A = law_arrays(kw.get("arm", "COVER"), kw.get("clients", tuple(range(K))))
    b, Q = forcing(kind, Bc, Nc, delta, noisevar_m0(sigma2, eta), X, A)
    if kind == "cover":
        Am = Am.copy()
        # memory rows are inert for COVER (zero); keep them zero so they stay 0
        Am[:, 2:, :] = 0; Am[:, :, 2:] = 0
    rm, rs = radii(P, Am, kind)
    if rs >= 1:
        return np.nan, np.nan, rm, rs
    Ebar = np.einsum('c,cij->ij', P, Am)
    bbar = P @ b
    m = np.linalg.solve(np.eye(n) - Ebar, bbar)
    L = second_moment_op(P, Am)
    cross = np.einsum('c,cij,j,ck->ik', P, Am, m, b)
    rhs = cross + cross.T + np.einsum('c,ci,cj->ij', P, b, b) + np.einsum('c,cij->ij', P, Q)
    X2 = np.linalg.solve(np.eye(n * n) - L, rhs.reshape(-1)).reshape(n, n)
    return m[0], X2[0, 0], rm, rs
