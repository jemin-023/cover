"""prover-2, E.R4 revision r1 checks.
(A) Exact worst-case sensitivity S* of the clipped aggregate to one client's report (R4.2, revised):
      odd n, c >= 1:            S* = max(2 w c M_hi, w(c M_hi + M_lo)     + Psi(M_hi) − Psi(M_lo))
      even n = 2q (q>=2), c>=2: S* = max(2 w c M_hi, w(c M_hi + o_(q−1)) + Psi(M_hi) − Psi(M_lo))
    Psi(mu) = sum_{j≠k} w_j min(n_j, c mu). Checked against brute force over the client's two reports (norm grid,
    directions ±V̂) with the other reports aligned (the worst case over the others' directions), and as an upper
    bound with random other directions; plus the referee's example (n=3, others (1e-3, 1), w = 1/3, c = 2 -> 1.333).
(B) Exact M0 mean-field objective weights along a curvature eigendirection h (common H, unclipped):
      omega_k(h) = rho_k pbar_k(h) / sum_j rho_j pbar_j(h),  pbar_k(h) = E[(1 − (1 − ηh)^a)/(a ηh) | k reports],
    with the exact reported-step laws (stochastic rounding + crash truncation int(f a)) of fedlora.py.
Seed 1019.
"""
import itertools
import numpy as np

rng = np.random.default_rng(1019)


def med(v):
    return float(np.median(v))


def agg(norms_all, dirs, w, c):
    mu = med(norms_all)
    f = np.minimum(norms_all, c * mu)
    return (w[:, None] * f[:, None] * dirs).sum(0)


def mhilo(o):
    o = np.sort(o)
    n = len(o) + 1
    if n % 2 == 1:
        q = (n - 1) // 2
        return o[q], o[q - 1], None
    q = n // 2
    return (o[q - 1] + o[q]) / 2, (o[q - 2] + o[q - 1]) / 2, o[q - 2]       # o[q-2] = o_(q-1) (1-based)


def S_formula(o, w, c):
    """w[0] is the client's weight, o the others' norms (w[1:] their weights)."""
    Mhi, Mlo, oq1 = mhilo(o)
    Psi = lambda mu: float((w[1:] * np.minimum(o, c * mu)).sum())
    low_own = Mlo if oq1 is None else oq1
    return max(2 * w[0] * c * Mhi, w[0] * (c * Mhi + low_own) + Psi(Mhi) - Psi(Mlo))


def S_brute(o, w, c, odirs=None, grid=None):
    """Exact over the client's directions (u = ΔV̂, u' = −ΔV̂ is optimal by the triangle inequality), brute force over
    the client's two norms on a grid; others' directions `odirs` (default: aligned = worst case)."""
    n = len(o) + 1
    if odirs is None:
        odirs = np.tile([1.0, 0.0], (n - 1, 1))
    if grid is None:
        grid = np.unique(np.concatenate([np.geomspace(1e-6, 1e6, 600), o, c * o, o / 2, 2 * o, np.array([0.0])]))
    mus = np.array([med(np.concatenate([[x], o])) for x in grid])
    phi = np.minimum(grid, c * mus)
    V = (w[1:, None, None] * np.minimum(o[:, None], c * mus[None, :])[:, :, None] * odirs[:, None, :]).sum(0)  # (G, 2)
    dV = np.linalg.norm(V[:, None, :] - V[None, :, :], axis=2)
    return float((w[0] * (phi[:, None] + phi[None, :]) + dV).max())


print("(A) exact worst-case sensitivity")
o = np.array([1e-3, 1.0]); w = np.full(3, 1 / 3)
print(f"  referee example: formula {S_formula(o, w, 2.0):.4f}, brute {S_brute(o, w, 2.0):.4f}, "
      f"r0 upper bound {2 * w[0] * 2 * 1 + (1 - w[0]) * 2 * (1 - 1e-3):.4f}")
worst_rel, worst_up = 0.0, 0.0
for trial in range(400):
    n = int(rng.integers(3, 8))
    c = 2.0 if n % 2 == 0 else float(rng.choice([1.0, 1.5, 2.0, 3.0]))
    o = rng.lognormal(0, 1.5, size=n - 1)
    w = rng.dirichlet(np.ones(n))
    grid = np.unique(np.concatenate([np.geomspace(1e-4, 1e4, 400), o, c * o, o / 2, 2 * o, np.array([0.0])]))
    f = S_formula(o, w, c)
    b = S_brute(o, w, c, grid=grid)
    worst_rel = max(worst_rel, abs(f - b) / f)
    od = rng.normal(size=(n - 1, 2)); od /= np.linalg.norm(od, axis=1, keepdims=True)
    bu = S_brute(o, w, c, odirs=od, grid=grid)
    worst_up = max(worst_up, bu / f)
print(f"  400 random cases (odd n: c in {{1,1.5,2,3}}; even n: c = 2): max |formula − brute|/formula = {worst_rel:.2e}; "
      f"random other directions: max brute/formula = {worst_up:.4f} (<= 1)")

print("\n(B) exact M0 mean-field weights along curvature eigendirection h (common H, unclipped)")
TAU = np.array([40, 20, 10, 4, 2]); P = np.array([1, .9, .8, .6, .5]); Q = np.array([0, .05, .1, .3, .3])
RHO = 0.703546
PI = np.full(5, 0.2)


def step_dist(k, cover):
    s = TAU[k]
    if k < 3 or not cover:
        base = {int(s): 1.0}
    else:
        x = RHO * s; lo = int(np.floor(x)); fr = x - lo
        base = {lo: 1 - fr, lo + 1: fr}
    out = {}
    for a, pa in base.items():
        out[a] = out.get(a, 0) + pa * (1 - Q[k])
        for j in range(a):
            out[j] = out.get(j, 0) + pa * Q[k] / a
    out.pop(0, None)
    tot = sum(out.values())
    return {a: v / tot for a, v in out.items()}, P[k] * tot


for cover, members, label in ((True, range(5), "COVER (all blocks)"), (False, range(5), "top-only top blocks"),
                              (False, range(3), "top-only lower blocks")):
    laws = [step_dist(k, cover) for k in range(5)]
    prep = np.array([l[1] for l in laws])
    members = list(members)
    rho = np.zeros(5)
    for z in itertools.product([0, 1], repeat=len(members)):
        pr = np.prod([prep[k] if zi else 1 - prep[k] for k, zi in zip(members, z)])
        R = [k for k, zi in zip(members, z) if zi]
        for k in R:
            rho[k] += pr * PI[k] / PI[R].sum()
    print(f"  {label}: rho = {np.round(rho, 4)}")
    for eh in (1e-4, 0.01, 0.05, 0.1, 0.2, 0.5):
        pbar = np.array([sum(q * (1 - (1 - eh) ** a) / (a * eh) for a, q in laws[k][0].items()) for k in range(5)])
        om = rho * pbar / (rho * pbar).sum()
        print(f"     ηh={eh:<6}: pbar = {np.round(pbar, 3)}  omega = {np.round(om, 4)}  (pi = 0.2)")
