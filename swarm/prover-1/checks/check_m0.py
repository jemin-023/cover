"""prover-1 checks for A1.M0 (unclipped COVER in the quadratic model M0), GPT-2 participation/step law.
(1) Lemma 1 report formula vs explicit local SGD.
(2) Lemma 2/3: stationary mean = thetabar = Abar^{-1} bbar (NOT theta*), by long simulation.
(3) Theorem A1.M0(b): E||e_T||^2 <= r^T V0 + (1+1/d) Z_r/(1-r) under (1+d) N_r <= r, checked by Monte Carlo.
Seeds >= 1000. Run: swarm/venv/bin/python swarm/prover-1/checks/check_m0.py"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from law import K, PI, TAU_EFF, configs, step_law

rng = np.random.default_rng(1001)
d, L = 6, 3                                   # 3 blocks of 2 coordinates, dense (cross-block) Hessians
eta = 0.02


def rand_psd(scale):
    Q, _ = np.linalg.qr(rng.standard_normal((d, d)))
    lam = scale * rng.uniform(0.05, 1.0, d)
    return Q @ np.diag(lam) @ Q.T


H = [rand_psd(s) for s in [2.0, 3.0, 5.0, 8.0, 10.0]]   # sharper curvature on the weak clients' losses
assert max(np.linalg.eigvalsh(h).max() for h in H) * eta <= 1
th = [rng.standard_normal(d) for _ in range(K)]
Hpi = sum(PI[k] * H[k] for k in range(K))
theta_star = np.linalg.solve(Hpi, sum(PI[k] * H[k] @ th[k] for k in range(K)))
sigma2 = 0.5                                    # per-step noise E||xi||^2 (isotropic)
I = np.eye(d)


def M(k, a):
    return (I - np.linalg.matrix_power(I - eta * H[k], a)) / (eta * a)


def noise_cov(k, a):
    C = np.zeros((d, d))
    for j in range(a):
        P = np.linalg.matrix_power(I - eta * H[k], j)
        C += P @ P.T
    return C * (sigma2 / d) / a ** 2


# ---- (1) report formula
x0 = rng.standard_normal(d)
for k, a in [(4, 1), (3, 3), (0, 40)]:
    x = x0.copy(); xis = rng.standard_normal((a, d))
    for j in range(a):
        x = x - eta * (H[k] @ (x - th[k]) + xis[j])
    y_loop = (x0 - x) / (eta * a)
    n = sum(np.linalg.matrix_power(I - eta * H[k], a - 1 - i) @ xis[i] for i in range(a)) / a
    y_form = M(k, a) @ (x0 - th[k]) + n
    print(f"(1) report formula k={k} a={a}: max err {np.abs(y_loop - y_form).max():.2e}")

# ---- exact enumeration of the round law
cfg = list(configs("COVER"))
Mc = {(k, a): M(k, a) for k in range(K) for a in step_law(k, "COVER")}
Nc = {(k, a): noise_cov(k, a) for k in range(K) for a in step_law(k, "COVER")}
Abar = np.zeros((d, d)); bbar = np.zeros(d)
for p, rep in cfg:
    piR = sum(PI[k] for k in rep)
    for k, a in rep.items():
        Abar += p * PI[k] / piR * Mc[k, a]
        bbar += p * PI[k] / piR * Mc[k, a] @ th[k]
theta_bar = np.linalg.solve(Abar, bbar)
F = lambda t: sum(PI[k] * 0.5 * (t - th[k]) @ H[k] @ (t - th[k]) for k in range(K))
print(f"(2) ||thetabar - theta*|| = {np.linalg.norm(theta_bar - theta_star):.4f}; "
      f"fixed-point loss bias F(thetabar)-F* = {F(theta_bar) - F(theta_star):.5f}")

# ---- (2) simulate COVER (explicit local SGD), heavy ball
def simulate(T, eta_s, beta, seed, theta0, record_mean_from=None):
    r = np.random.default_rng(seed)
    alpha_scale = eta_s * eta * TAU_EFF
    th_t = theta0.copy(); m = np.zeros(d); acc = np.zeros(d); n_acc = 0
    laws = [step_law(k, "COVER") for k in range(K)]
    for t in range(T):
        reps = {}
        for k in range(K):
            items = list(laws[k].items()); probs = np.array([pp for _, pp in items])
            u = r.random()
            if u >= probs.sum():
                continue
            a = items[int(np.searchsorted(np.cumsum(probs), u, side="right"))][0]
            x = th_t.copy()
            for j in range(a):
                x = x - eta * (H[k] @ (x - th[k]) + r.standard_normal(d) * np.sqrt(sigma2 / d))
            reps[k] = (th_t - x) / (eta * a)
        if reps:
            piR = sum(PI[k] for k in reps)
            g = sum(PI[k] / piR * y for k, y in reps.items())
            m = beta * m - eta * TAU_EFF * g
            th_t = th_t + eta_s * m
        if record_mean_from is not None and t >= record_mean_from:
            acc += th_t; n_acc += 1
    return th_t, (acc / n_acc if n_acc else None)


eta_s, beta = 1.0, 0.5
alpha = eta_s * eta * TAU_EFF
_, mean_sim = simulate(60000, eta_s, beta, 1002, theta_bar.copy(), record_mean_from=0)
print(f"(2) long-run mean: ||mean - thetabar|| = {np.linalg.norm(mean_sim - theta_bar):.4f}, "
      f"||mean - theta*|| = {np.linalg.norm(mean_sim - theta_star):.4f}  (alpha = {alpha:.3f})")

# ---- (3) Lyapunov bound
lam = np.linalg.eigvalsh(Abar)
def gam(r, l):
    s = 1 + beta - alpha * l
    return r ** 2 * (r + beta) / ((r - beta) * ((r + beta) ** 2 - r * s ** 2))
def rho_T(l):
    s = 1 + beta - alpha * l
    return max(abs(np.roots([1, -s, beta])))
r0 = max(rho_T(l) for l in lam) ** 2
w, U = np.linalg.eigh(Abar)
best = None
for r in np.linspace(r0 + 1e-4, 0.99999, 4000):
    G = U @ np.diag([gam(r, l) for l in w]) @ U.T
    EGE = np.zeros((d, d)); Z = 0.0
    for p, rep in cfg:
        piR = sum(PI[k] for k in rep)
        A = sum(PI[k] / piR * Mc[k, a] for k, a in rep.items())
        c = sum(PI[k] / piR * Mc[k, a] @ (theta_bar - th[k]) for k, a in rep.items())
        Nn = sum((PI[k] / piR) ** 2 * Nc[k, a] for k, a in rep.items())
        E = A - Abar
        EGE += p * E @ G @ E
        Z += p * (c @ G @ c + np.trace(G @ Nn))
    N_r = alpha ** 2 * np.linalg.eigvalsh(EGE).max(); Z_r = alpha ** 2 * Z
    if N_r < r:
        dlt = r / N_r - 1
        stat = (1 + 1 / dlt) * Z_r / (1 - r)
        if best is None or stat < best[1]:
            best = (r, stat, N_r, Z_r, dlt)
    if r > r0 + 0.05 and best is not None and r > best[0] + 0.05:
        break
r, stat, N_r, Z_r, dlt = best
print(f"(3) r0 = rho(Tbar)^2 = {r0:.5f}; chosen r = {r:.5f}, N_r = {N_r:.4f}, Z_r = {Z_r:.4f}, delta = {dlt:.3f}")
print(f"(3) stationary bound on E||e||^2: {stat:.4f}")
# Monte Carlo stationary E||e||^2
errs = []
for rep_i in range(40):
    thT, _ = simulate(400, eta_s, beta, 2000 + rep_i, theta_bar.copy())
    errs.append(np.sum((thT - theta_bar) ** 2))
print(f"(3) Monte Carlo E||e_T||^2 (T=400 from thetabar, 40 reps) = {np.mean(errs):.4f} +- {np.std(errs)/np.sqrt(40):.4f}"
      f"  -> bound holds: {np.mean(errs) <= stat}")

# ---- (3b) stationary small-gain bound at r = 1:  E||e_inf||^2 <= Z_1 / (1 - N_1)   (A1.M0 Thm part (c))
G = U @ np.diag([gam(1.0, l) for l in w]) @ U.T
EGE = np.zeros((d, d)); Z = 0.0
for p, rep in cfg:
    piR = sum(PI[k] for k in rep)
    A = sum(PI[k] / piR * Mc[k, a] for k, a in rep.items())
    c = sum(PI[k] / piR * Mc[k, a] @ (theta_bar - th[k]) for k, a in rep.items())
    Nn = sum((PI[k] / piR) ** 2 * Nc[k, a] for k, a in rep.items())
    E = A - Abar
    EGE += p * E @ G @ E
    Z += p * (c @ G @ c + np.trace(G @ Nn))
N1 = alpha ** 2 * np.linalg.eigvalsh(EGE).max(); Z1 = alpha ** 2 * Z
print(f"(3b) N_1 = {N1:.4f}, Z_1 = {Z1:.4f}, stationary bound Z_1/(1-N_1) = {Z1/(1-N1):.4f} vs MC {np.mean(errs):.4f}")
