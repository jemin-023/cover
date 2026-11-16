"""prover-2 checks for Claim E.R3 (fixed-point sensitivity to permanently dropping client k), M0, unclipped COVER
with partial participation, stochastic step counts (GPT-2 laws scaled), FedNova-uniform renormalised weights, heavy ball.

(1) exact identity θ°' − θ° = G'^{-1}[ρ_k P̄_k ∇F_k(θ°) − Σ_{j≠k}(ρ'_j − ρ_j) P̄_j ∇F_j(θ°)] on random instances
(2) bound ‖θ°' − θ°‖ ≤ ρ_k(‖P̄_k∇F_k(θ°)‖ + max_{j≠k}‖P̄_j∇F_j(θ°)‖)/λ_min(G')
(3) simulation of the algorithm: long-run average iterate ≈ θ° before the drop and ≈ θ°' after (mean-field check)
(4) clipped variant: deterministic one-round removal bound ‖A_R − A_{R\\k}‖ ≤ w_k(‖ỹ_k‖ + cμ') + (1−w_k)c|μ−μ'|
Seeds >= 1000.
"""
import itertools
import numpy as np

rng = np.random.default_rng(1013)
K, D = 5, 4
PI = np.full(K, 0.2)
P_REP = np.array([1.0, 0.89775, 0.792, 0.5344, 0.3805])        # COVER report probabilities (E.R4 / addendum)
STEPS = [{8: 1.0}, {4: 1.0}, {2: 1.0}, {1: 0.4, 2: 0.6}, {1: 0.7, 2: 0.3}]   # scaled-down step laws (law of reported a)
eta = 0.05


def shares(p, members):
    rho = np.zeros(K)
    for pat in itertools.product([0, 1], repeat=len(members)):
        pr = np.prod([p[m] if b else 1 - p[m] for m, b in zip(members, pat)])
        R = [m for m, b in zip(members, pat) if b]
        for m in R:
            rho[m] += pr * PI[m] / PI[R].sum()
    return rho


def Pbar(H, law):
    out = np.zeros((D, D))
    for a, q in law.items():
        out += q * sum(np.linalg.matrix_power(np.eye(D) - eta * H, s) for s in range(a)) / a
    return out


def instance():
    H = []
    for _ in range(K):
        M = rng.normal(size=(D, D))
        h = M @ M.T / D + 0.3 * np.eye(D)
        h /= max(1.0, np.linalg.eigvalsh(h).max() * eta * 1.05)      # keep eta*lambda_max < 1 (P̄ ⪰ 0)
        H.append(h)
    th = [rng.normal(size=D) * 2 for _ in range(K)]
    return H, th


def fixed_point(H, th, rho, Pb, members):
    G = sum(rho[j] * Pb[j] @ H[j] for j in members)
    rhs = sum(rho[j] * Pb[j] @ H[j] @ th[j] for j in members)
    return np.linalg.solve(G, rhs), G


worst_id, worst_ratio = 0.0, 0.0
for trial in range(300):
    H, th = instance()
    Pb = [Pbar(H[j], STEPS[j]) for j in range(K)]
    rho = shares(P_REP, list(range(K)))
    th0, G = fixed_point(H, th, rho, Pb, range(K))
    for k in range(1, K):                                     # client 0 never drops (keeps R nonempty)
        mem = [j for j in range(K) if j != k]
        rho2 = shares(P_REP, mem)
        th1, G2 = fixed_point(H, th, rho2, Pb, mem)
        grad = [H[j] @ (th0 - th[j]) for j in range(K)]
        pred = np.linalg.solve(G2, rho[k] * Pb[k] @ grad[k] - sum((rho2[j] - rho[j]) * Pb[j] @ grad[j] for j in mem))
        worst_id = max(worst_id, np.linalg.norm(pred - (th1 - th0)) / np.linalg.norm(th1 - th0))
        assert all(rho2[j] >= rho[j] - 1e-12 for j in mem) and abs(sum(rho2[j] - rho[j] for j in mem) - rho[k]) < 1e-9
        bound = rho[k] * (np.linalg.norm(Pb[k] @ grad[k]) + max(np.linalg.norm(Pb[j] @ grad[j]) for j in mem)) \
            / np.linalg.eigvalsh((G2 + G2.T) / 2).min()
        worst_ratio = max(worst_ratio, np.linalg.norm(th1 - th0) / bound)
print(f"(1) exact identity: max relative error {worst_id:.2e};  (2) max ‖Δθ°‖/bound = {worst_ratio:.4f} (<= 1)")
rho = shares(P_REP, list(range(K)))
print(f"    rho (COVER, GPT-2 report law) = {np.round(rho, 4)}; drop k=3: Σ|ρ'−ρ| = {rho[3]:.4f}; drop k=4: {rho[4]:.4f}")

# (3) simulation
H, th = instance()
Pb = [Pbar(H[j], STEPS[j]) for j in range(K)]
th0, _ = fixed_point(H, th, shares(P_REP, range(K)), Pb, range(K))
k = 4
mem = [j for j in range(K) if j != k]
th1, _ = fixed_point(H, th, shares(P_REP, mem), Pb, mem)
thpi = np.linalg.solve(sum(PI[j] * H[j] for j in range(K)), sum(PI[j] * H[j] @ th[j] for j in range(K)))
T, sigma, eta_s, beta = 60000, 0.3, 0.5, 0.5
tau_eff = 3.0
theta, buf = np.zeros(D), np.zeros(D)
avg0, avg1, n0, n1 = np.zeros(D), np.zeros(D), 0, 0
for t in range(T):
    active = [j for j in range(K) if not (t >= T // 2 and j == k)]
    R = [j for j in active if rng.random() < P_REP[j]]
    reps = []
    for j in R:
        a = rng.choice(list(STEPS[j].keys()), p=list(STEPS[j].values()))
        x = theta.copy()
        for s in range(a):
            x -= eta * (H[j] @ (x - th[j]) + sigma * rng.normal(size=D))
        reps.append((theta - x) / (eta * a))
    w = PI[R] / PI[R].sum()
    delta = -eta * tau_eff * sum(wi * y for wi, y in zip(w, reps))
    buf = beta * buf + delta
    theta = theta + eta_s * buf
    if T // 4 <= t < T // 2:
        avg0 += theta; n0 += 1
    if t >= 3 * T // 4:
        avg1 += theta; n1 += 1
avg0 /= n0; avg1 /= n1
print(f"(3) simulation: |avg before − θ°| = {np.linalg.norm(avg0 - th0):.4f}, |avg after − θ°'| = "
      f"{np.linalg.norm(avg1 - th1):.4f}; for scale |θ° − θ*_π| = {np.linalg.norm(th0 - thpi):.4f} "
      f"(participation bias), |θ°' − θ°| = {np.linalg.norm(th1 - th0):.4f}")

# (4) clipped one-round removal bound
c = 2.0
worst = 0.0
for trial in range(20000):
    n = int(rng.integers(3, 8))
    ys = rng.normal(size=(n, 3)) * rng.lognormal(0, 1.5, size=(n, 1))
    pis = rng.dirichlet(np.ones(n))
    w = pis / pis.sum()
    nr = np.linalg.norm(ys, axis=1)
    mu = np.median(nr)
    A = (w * np.minimum(1, c * mu / nr))[:, None] * ys
    A = A.sum(0)
    w2 = pis[1:] / pis[1:].sum()
    mu2 = np.median(nr[1:])
    A2 = ((w2 * np.minimum(1, c * mu2 / nr[1:]))[:, None] * ys[1:]).sum(0)
    bound = w[0] * (min(nr[0], c * mu) + c * mu2) + (1 - w[0]) * c * abs(mu - mu2)
    worst = max(worst, np.linalg.norm(A - A2) / bound)
print(f"(4) clipped removal: max ‖A_R − A_(R minus k)‖ / bound = {worst:.4f} (<= 1)")
