"""C.3 sub-check (a): re-derive w* and nu* independently.
 (a1) numpy: brute-force KKT of the QP  min J_g(W) s.t. sum_k W[omega,k] = 1 on every omega with reporters,
      on random small instances (random K, p, q, s, pi, t2, s2, R incl. R < 1), vs the closed form of C3(i).
 (a2) sympy: exact rational KKT on a tiny instance vs the closed form (symbolic equality).
 (a3) J really is minimised: random feasible perturbations never decrease J."""
import itertools
import numpy as np
import sympy as sp
from m0_sim import make_world
from pw_cover import omega_table, nu_star, pw_weights, J

rng = np.random.default_rng(1600)


def kkt_numpy(P, N, t2, s2, R, pi):
    idx = [(o, k) for o in range(len(P)) for k in range(N.shape[1]) if N[o, k] > 0]
    nv = len(idx)
    K = N.shape[1]
    A = np.zeros((K, nv))
    D = np.zeros(nv)
    for i, (o, k) in enumerate(idx):
        A[k, i] = P[o]
        D[i] = P[o] * (t2 + s2 / N[o, k])
    Q = t2 * (R - 1) * A.T @ A + np.diag(D)              # J = x'Qx - 2 t2 R pi'A x + const
    lin = 2 * t2 * R * A.T @ pi
    oms = sorted({o for o, _ in idx})
    C = np.zeros((len(oms), nv))
    for i, (o, k) in enumerate(idx):
        C[oms.index(o), i] = 1
    KKT = np.block([[2 * Q, C.T], [C, np.zeros((len(oms), len(oms)))]])
    rhs = np.concatenate([lin, np.ones(len(oms))])
    sol = np.linalg.solve(KKT, rhs)
    W = np.zeros(N.shape)
    for i, (o, k) in enumerate(idx):
        W[o, k] = sol[i]
    return W, Q, C


lines = []
worst = 0.0
for trial in range(60):
    K = int(rng.integers(2, 5))
    s = rng.integers(1, 5, K)
    s[0] = max(s[0], 2)
    weak = np.zeros(K, bool)
    weak[1:] = rng.random(K - 1) < 0.5
    w = make_world(seed=1600 + trial, K=K, L=3, d=1, top_k=1, s=s, p=np.r_[1.0, rng.uniform(.3, 1, K - 1)],
                   q=np.r_[0.0, rng.uniform(0, .4, K - 1)], pi=rng.dirichlet(np.ones(K)), weak=weak, sigma=1)
    rho = float(rng.uniform(0.2, 0.9))
    t2, s2, R = float(rng.uniform(.01, 2)), float(rng.uniform(.01, 2)), float(rng.choice([0.3, 0.8, 1.0, 2.5, 10]))
    for alloc in ("COVER", "top"):
        for g in ("T", "B"):
            P, N = omega_table(w, alloc, g, rho)
            nu = nu_star(P, N, t2, s2, R, w.pi)
            Wc = pw_weights(N, nu, t2, s2, R, w.pi)
            Wk, Q, C = kkt_numpy(P, N, t2, s2, R, w.pi)
            err = np.abs(Wc - Wk).max()
            worst = max(worst, err)
            # (a3) perturbation check
            Jc = J(P, N, Wc, t2, s2, R, w.pi)
            dec = 0
            for _ in range(20):
                Dl = rng.standard_normal(N.shape) * (N > 0)
                nrep = (N > 0).sum(1, keepdims=True)
                Dl = np.where(N > 0, Dl - Dl.sum(1, keepdims=True) / np.maximum(nrep, 1), 0)
                if J(P, N, Wc + 1e-2 * Dl, t2, s2, R, w.pi) < Jc - 1e-12:
                    dec += 1
            lines.append(f"trial {trial} K={K} {alloc} {g} R={R} |omega|={len(P)} max|w_closed - w_KKT|={err:.2e} "
                         f"perturbations that lower J: {dec}/20")
print("\n".join(lines[-10:]))
print(f"(a1) worst |closed form - brute-force KKT| over {len(lines)} cases: {worst:.3e}")

# (a2) sympy exact: K=2, client 0 always 2 steps; client 1 reports with steps 1 or 2 or not at all
p1, q1 = sp.Rational(3, 5), sp.Rational(1, 4)
t2, s2, R = sp.Rational(1, 2), sp.Rational(3, 2), sp.Rational(7, 3)
pi = sp.Matrix([sp.Rational(2, 5), sp.Rational(3, 5)])
# omega: (n0, n1) in {(2,0),(2,1),(2,2)} with probs
Pw = [1 - p1, p1 * q1, p1 * (1 - q1)]          # n1 = 0, 1 (crash floor(f*2) in {0,1}: simplified law), 2
Nw = [(2, 0), (2, 1), (2, 2)]
x = sp.symbols("x0:6")                         # W[omega, k]
W = sp.Matrix(3, 2, x)
nu = sp.Matrix([sum(Pw[o] * W[o, k] for o in range(3)) for k in range(2)])
Jexpr = t2 * R * ((nu - pi).T * (nu - pi))[0] - t2 * (nu.T * nu)[0]
for o in range(3):
    for k in range(2):
        if Nw[o][k] > 0:
            Jexpr += Pw[o] * (t2 + s2 / Nw[o][k]) * W[o, k] ** 2
lam = sp.symbols("l0:3")
cons = [W[0, 1], W[0, 0] - 1, W[1, 0] + W[1, 1] - 1, W[2, 0] + W[2, 1] - 1]
Lg = Jexpr - sum(l * c for l, c in zip(lam, cons[1:])) - sp.Symbol("m") * cons[0]
eqs = [sp.diff(Lg, v) for v in x] + cons
sol = sp.solve(eqs, list(x) + list(lam) + [sp.Symbol("m")], dict=True)[0]
Wsym = np.array([[float(sol[W[o, k]]) for k in range(2)] for o in range(3)])
Pn = np.array([float(v) for v in Pw])
Nn = np.array(Nw)
nun = nu_star(Pn, Nn, float(t2), float(s2), float(R), np.array([0.4, 0.6]))
Wcl = pw_weights(Nn, nun, float(t2), float(s2), float(R), np.array([0.4, 0.6]))
print("(a2) sympy exact W*:\n", np.array([[sol[W[o, k]] for k in range(2)] for o in range(3)]))
print("(a2) closed form W*:\n", Wcl, "\n max diff", np.abs(Wsym - Wcl).max())
print("RESULT (a):", "PASS" if worst < 1e-8 and np.abs(Wsym - Wcl).max() < 1e-12 and
      all(" 0/20" in l for l in lines) else "FAIL")
