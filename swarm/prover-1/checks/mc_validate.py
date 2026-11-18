"""Validate c5_core.stationary (exact) against direct Monte-Carlo of the 1-D M0 model, for COVER, mem(gamma=1),
mem(kalman r=4), VR (FedVARP). Client-specific curvature, heterogeneity, additive noise. Seed 4001."""
import numpy as np
from c5_core import *

rng = np.random.default_rng(4001)
h = np.array([1.0, 0.6, 1.4, 0.8, 1.2]); eta = 0.05; X = eta * h
theta_k = np.array([0.3, -0.2, 0.5, -0.6, 0.1]); Hpi = PI @ h
theta_star = (PI * h) @ theta_k / Hpi; delta = theta_star - theta_k
sigma2 = 0.5
P, CHI, A = law_arrays()
Prep = p_rep()
cases = [("cover", {}, 0.4, 0.5), ("mem", dict(gamma=("one", None)), 0.4, 0.5),
         ("mem", dict(gamma=("kalman", 4.0)), 0.4, 0.5), ("vr", dict(gamma=("one", None), vr_w=PI / Prep), 0.3, 0.5)]
for method, kw, es, b in cases:
    me, e2, rm, rs = stationary(method, X, eta, es, b, delta, sigma2, **kw)
    # Monte-Carlo
    n = 4000; T = 1500
    e = np.zeros(n); ep = np.zeros(n); u = np.zeros((n, K)); acc1 = 0; acc2 = 0; cnt = 0
    g = gamma_fn(*kw.get("gamma", ("one", None)))
    for t in range(T):
        idx = rng.choice(len(P), size=n, p=P)
        chi = CHI[idx]; a = A[idx]
        f = phi(a, X[None, :]) * chi
        c = es * TAU_EFF * PI[None, :] * f
        nv = noisevar_m0(sigma2, eta)(a, X)
        noise = np.sqrt(nv) * rng.standard_normal((n, K)) * chi
        rep = c * (e[:, None] + delta[None, :]) + es * TAU_EFF * PI[None, :] * noise   # c-units report incl. noise
        if method == "cover":
            piR = (chi * PI[None, :]).sum(1)
            S = rep.sum(1) / piR
        elif method == "mem":
            xi = g(a) * chi
            u = (1 - xi) * u + xi * rep
            S = u.sum(1)
        else:
            Wr = kw["vr_w"] / PI
            xi = g(a) * chi
            S = (u + chi * Wr[None, :] * (rep - u)).sum(1)
            u = (1 - xi) * u + xi * rep
        e, ep = (1 + b) * e - b * ep - S, e
        if t >= 500:
            acc1 += e.mean(); acc2 += (e ** 2).mean(); cnt += 1
    print(f"{method:5s} {kw.get('gamma','')} exact: E e={me:+.5f} E e^2={e2:.6f} (rho_mean={rm:.3f}, rho_ms={rs:.3f}) | "
          f"MC: E e={acc1/cnt:+.5f} E e^2={acc2/cnt:.6f}", flush=True)
