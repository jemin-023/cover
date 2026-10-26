"""Numerical checks of the closed-form claims used in the CHORUS derivation. Exits with status 1 if one fails."""
import sys
import itertools
import numpy as np

rng = np.random.default_rng(0)

# 1. FedAvg-LoRA aggregation error == weighted cross-covariance of factors
K, m, n, r = 5, 12, 9, 3
p = rng.dirichlet(np.ones(K))
B = rng.normal(size=(K, m, r))
A = rng.normal(size=(K, r, n))
exact = sum(p[k] * B[k] @ A[k] for k in range(K))
naive = sum(p[k] * B[k] for k in range(K)) @ sum(p[k] * A[k] for k in range(K))
Bbar, Abar = np.tensordot(p, B, 1), np.tensordot(p, A, 1)
cov = sum(p[k] * (B[k] - Bbar) @ (A[k] - Abar) for k in range(K))
print("[1] ||exact - naive - Cov_p(B,A)||_F =", np.linalg.norm(exact - naive - cov))

# 2. Quiet dominance: renormalised FedAvg with Bernoulli availability
pk = np.array([0.6, 0.1, 0.1, 0.1, 0.1])
qk = np.array([1.0, 0.5, 0.5, 0.5, 0.5])
tau = 10 * pk / pk.min()            # fixed local epochs => tau_k proportional to n_k
rho = np.zeros(K)
for mask in itertools.product([0, 1], repeat=K):
    mask = np.array(mask)
    prob = np.prod(np.where(mask == 1, qk, 1 - qk))
    if mask.sum() == 0:
        continue
    rho += prob * mask * pk / (mask * pk).sum()
eff = tau * rho / (tau * rho).sum()
print("[2] rho (participation-renormalised share) =", rho.round(4), "sum", rho.sum().round(4))
print("    effective objective weights p~ =", eff.round(4))

# 3. EB posterior-mean weights == Donahue-Kleinberg fine-grained optimal weights
s2 = rng.uniform(0.1, 3.0, size=K)          # within-client measurement variances
t2 = 0.7                                    # between-client variance
V = s2 + t2
w = 1 / V
lam = t2 / V
j = 2
eb = (1 - lam[j]) * w / w.sum()
eb[j] += lam[j]
S = (w.sum() - w[j])
dk = (1 / V) * (V[j] - t2) / (1 + V[j] * S)
dk[j] = (1 + t2 * S) / (1 + V[j] * S)
print("[3] max|EB weights - D&K weights| =", np.abs(eb - dk).max())

# 4. Influence of client k under target pi, and its ceiling as s2_k -> 0
pi = np.full(K, 1 / K)


def omega(s2v, t2v, piv):
    Vv = s2v + t2v
    wv, lv = 1 / Vv, t2v / Vv
    deleg = (piv * (1 - lv)).sum()
    return piv * lv + deleg * wv / wv.sum()


om = omega(s2, t2, pi)
print("[4] omega =", om.round(4), "sum", om.sum().round(6))
s2_big = s2.copy()
s2_big[0] = 1e-12                          # client 0 becomes infinitely data-rich
om_big = omega(s2_big, t2, pi)
Sother = (1 / (s2[1:] + t2)).sum()
ceiling = pi[0] + (pi[1:] * (s2[1:] / (s2[1:] + t2))).sum() * (1 / t2) / (1 / t2 + Sother)
print("    omega_0 with s2_0->0 =", om_big[0].round(6), " closed-form ceiling =", round(ceiling, 6))

# 5. Monte-Carlo MSE: EB vs pi-weighted naive vs inverse-variance (fixed effects)
D, trials = 200, 4000
mu = rng.normal(size=D)
err = {"naive_pi": 0.0, "fixed_effects": 0.0, "EB": 0.0}
for _ in range(trials):
    g = mu + np.sqrt(t2) * rng.normal(size=(K, D))
    y = g + np.sqrt(s2)[:, None] * rng.normal(size=(K, D))
    target = pi @ g
    err["naive_pi"] += np.sum((pi @ y - target) ** 2)
    wfe = (1 / s2) / (1 / s2).sum()
    err["fixed_effects"] += np.sum((wfe @ y - target) ** 2)
    err["EB"] += np.sum((omega(s2, t2, pi) @ y - target) ** 2)
for k_, v in err.items():
    print(f"[5] MSE {k_:14s} = {v / trials / D:.4f}")

# 7. Factorised form omega_k = (pi_k (1 + t2 W_-k) + Lambda_-k) * w_k / (w_k + W_-k)
wv, lv = 1 / (s2 + t2), t2 / (s2 + t2)
fact = np.empty(K)
for k_ in range(K):
    o = np.arange(K) != k_
    W_o = wv[o].sum()
    Lam_o = (pi[o] * (1 - lv[o])).sum()
    fact[k_] = (pi[k_] * (1 + t2 * W_o) + Lam_o) * wv[k_] / (wv[k_] + W_o)
print("[7] max|omega - factorised form| =", np.abs(fact - om).max())

# 8. omega solves  min_{sum a = 1}  t2 ||a - pi||^2 + sum a_k^2 v_k   (BLUP / ridge form)
M = np.diag(2 * (t2 + s2))
KKT = np.block([[M, np.ones((K, 1))], [np.ones((1, K)), np.zeros((1, 1))]])
sol = np.linalg.solve(KKT, np.concatenate([2 * t2 * pi, [1.0]]))[:K]
print("[8] max|omega - QP solution| =", np.abs(sol - om).max())

# 9. Perturbation bound when one client's variance changes (dropout): ||w^p - w^a|| <= w^a_j |dv| / t2
worst = 0.0
for _ in range(2000):
    s2r = rng.uniform(0.01, 5.0, size=K)
    t2r = rng.uniform(0.05, 3.0)
    pir = rng.dirichlet(np.ones(K))
    j_ = rng.integers(K)
    s2a = s2r.copy()
    s2a[j_] += rng.uniform(0.0, 20.0)                     # absent: memory variance inflated by drift
    op, oa = omega(s2r, t2r, pir), omega(s2a, t2r, pir)
    bound = oa[j_] * abs(s2a[j_] - s2r[j_]) / t2r
    worst = max(worst, np.linalg.norm(op - oa) / bound)
print("[9] max ratio ||w^p - w^a|| / bound over 2000 random cases =", round(worst, 4), "(<= 1 required)")

# 10. chi^2(w || pi) for the FedAvg surrogate weights of [2] vs uniform target
chi2 = np.sum((eff - pi) ** 2 / pi)
print("[10] chi^2(FedAvg effective || uniform pi) =", round(chi2, 3))

# 11. Excess risk of any rule a (sum a = 1): R(a) - R(omega) = (a - omega)^T (t2 I + diag v)(a - omega)
def risk(a, s2v, t2v, piv):
    return t2v * np.sum((a - piv) ** 2) + np.sum(a ** 2 * s2v)


worst11, worst12 = 0.0, 0.0
for _ in range(2000):
    s2r = rng.uniform(0.01, 5.0, size=K)
    t2r = rng.uniform(0.05, 3.0)
    pir = rng.dirichlet(np.ones(K))
    o = omega(s2r, t2r, pir)
    a = rng.dirichlet(np.ones(K))
    lhs = risk(a, s2r, t2r, pir) - risk(o, s2r, t2r, pir)
    rhs = (a - o) @ ((t2r + s2r) * (a - o))
    worst11 = max(worst11, abs(lhs - rhs))
    # 12. ||omega - pi||_1 <= 2 * Lambda
    Lam = np.sum(pir * s2r / (t2r + s2r))
    worst12 = max(worst12, np.abs(o - pir).sum() / (2 * Lam))
print("[11] max|excess risk - quadratic form| over 2000 cases =", worst11)
print("[12] max ||omega - pi||_1 / (2 Lambda) over 2000 cases =", round(worst12, 4), "(<= 1 required)")

# 6. Scalar Kalman steady state for random walk (Q) + measurement noise (s2)
Q, s2m = 0.01, 1.0
P = 10.0
for _ in range(10000):
    Pp = P + Q
    P = Pp * s2m / (Pp + s2m)
print("[6] Kalman steady P =", round(P, 6), " closed form =", round((-Q + np.sqrt(Q * Q + 4 * Q * s2m)) / 2, 6))

# Exit status (audit 2026-10-25: the script used to print without ever failing). Each check tests its finite
# numerical example only; [2] and [10] are descriptive. [5] compares three linear rules, not every estimator.
fails = [name for name, ok in (
    ("[1]", np.linalg.norm(exact - naive - cov) < 1e-10),
    ("[3]", np.abs(eb - dk).max() < 1e-10),
    ("[4]", abs(om_big[0] - ceiling) < 1e-6),
    ("[5]", err["EB"] <= min(err["naive_pi"], err["fixed_effects"])),
    ("[6]", abs(P - (-Q + np.sqrt(Q * Q + 4 * Q * s2m)) / 2) < 1e-6),
    ("[7]", np.abs(fact - om).max() < 1e-10),
    ("[8]", np.abs(sol - om).max() < 1e-10),
    ("[9]", worst <= 1),
    ("[11]", worst11 < 1e-10),
    ("[12]", worst12 <= 1)) if not ok]
print("FAILED: " + ", ".join(fails) if fails else "all checks PASS")
sys.exit(1 if fails else 0)
