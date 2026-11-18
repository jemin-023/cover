"""Falsifier's independent EXACT stationary excess in model M0-lin with common curvature H (any PD H, cross-block
allowed), for any metadata-measurable weight rule.  Derivation (mine):
  with common H and sum_k w^g_k = 1 on every group (A9: client 0 always reports), the server direction is
  g = tau_eff (H th - u_t),  u_t = sum_g P_g [Gamma w^g(omega_t) + sum_k w^g_k n_k],  Gamma = H [th_1..th_K],
  n_k ~ (0, diag(sig2_g)/n_{g,k}) on the coordinates of group g.  u_t is iid over rounds, so (th, m) is an LTI system
  x' = A x + B u:  m' = beta m - eta tau_eff (H th - u),  th' = th + eta_s m'.
  mean: th_bar = H^-1 E u;  Cov: discrete Lyapunov with Cov(u) = sum_{g,h} P_g Gamma Cov(w^g,w^h) Gamma^T P_h
  + sum_g P_g diag(sig2) E sum_k (w^g_k)^2 / n_{g,k}.
  excess = 1/2 (th_bar - th*)^T H (th_bar - th*) + 1/2 tr(H Sigma_th),  th* = H^-1 Gamma pi.
"""
import itertools
import numpy as np
from scipy.linalg import solve_discrete_lyapunov
from m0_sim import step_dist


def joint_table(w, alloc, rho):
    """P (n,), NT (n,K), NB (n,K): steps run on top / lower group per client.  alloc: 'COVER' | 'top'."""
    laws = []
    for k in range(w.K):
        weak = w.lowest[k] > 0
        dist = step_dist(w, k, rho if (weak and alloc == "COVER") else "full")
        reachB = not (weak and alloc == "top")
        laws.append([(a, p, reachB) for a, p in enumerate(dist) if p > 0])
    P, NT, NB = [], [], []
    for combo in itertools.product(*laws):
        P.append(np.prod([c[1] for c in combo]))
        NT.append([c[0] for c in combo])
        NB.append([c[0] if c[2] else 0 for c in combo])
    return np.array(P), np.array(NT), np.array(NB)


def excess(w, H, th, sig2, alloc, rho, rule, eta, eta_s, beta, top_k=2, d=None):
    """th (K,P) client optima; sig2 (P,) per-coordinate per-step noise variance; rule(N, g) -> W (n,K) rows sum 1.
    returns dict(total, bias, var)."""
    P_, NT, NB = joint_table(w, alloc, rho)
    Pdim = H.shape[0]
    dd = w.d if d is None else d
    lowT = (w.L - top_k) * dd
    isT = np.arange(Pdim) >= lowT
    WT, WB = rule(NT, "T"), rule(NB, "B")
    Gam = H @ th.T                                                    # (P,K)
    nuT, nuB = P_ @ WT, P_ @ WB
    Eu = np.where(isT, Gam @ nuT, Gam @ nuB)
    # Cov of forcing: per omega vector v_omega = P_T Gam wT + P_B Gam wB
    V = np.where(isT[None, :], WT @ Gam.T, WB @ Gam.T)               # (n,P)
    Vc = V - Eu
    Cu = (Vc * P_[:, None]).T @ Vc
    with np.errstate(divide="ignore", invalid="ignore"):
        qT = P_ @ np.where(NT > 0, WT ** 2 / np.maximum(NT, 1), 0).sum(1)
        qB = P_ @ np.where(NB > 0, WB ** 2 / np.maximum(NB, 1), 0).sum(1)
    Cu = Cu + np.diag(sig2 * np.where(isT, qT, qB))
    a = eta * w.tau_eff
    I = np.eye(Pdim)
    Z = np.zeros((Pdim, Pdim))
    A = np.block([[I - eta_s * a * H, eta_s * beta * I], [-a * H, beta * I]])
    B = np.vstack([eta_s * a * I, a * I])
    if np.abs(np.linalg.eigvals(A)).max() >= 1:
        return dict(total=np.inf, bias=np.inf, var=np.inf)
    Sx = solve_discrete_lyapunov(A, B @ Cu @ B.T)
    St = Sx[:Pdim, :Pdim]
    thbar = np.linalg.solve(H, Eu)
    thstar = np.linalg.solve(H, Gam @ w.pi)
    e = thbar - thstar
    bias = 0.5 * e @ H @ e
    var = 0.5 * np.trace(H @ St)
    return dict(total=bias + var, bias=bias, var=var, nuT=nuT, nuB=nuB)
