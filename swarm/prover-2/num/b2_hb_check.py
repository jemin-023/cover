"""prover-2: check Prop B.2-N (heavy ball): the exact mean recursion of COVER-as-coded (M0, common H, unclipped, GPT-2
participation/step laws, η_t = η0/(1+t/20), η_s, β) converges to θ_ρ, so the asymptotic gradient error is
E‖∇F_π(θ_ρ)‖² = D Σ(ρ−π)²τ² > 0. Deterministic per-eigendirection recursion; long horizon. Seed 1021 (offsets)."""
import numpy as np
rho = np.array([0.2982, 0.2557, 0.2171, 0.1359, 0.0932]); PI = np.full(5, .2)
laws = [{40: 1.0}, None, None, None, None]
import itertools
TAU = np.array([40, 20, 10, 4, 2]); Q = np.array([0, .05, .1, .3, .3]); R = 0.703546
def law(k):
    s = TAU[k]
    base = {int(s): 1.0} if k < 3 else {int(np.floor(R*s)): 1-(R*s-np.floor(R*s)), int(np.floor(R*s))+1: R*s-np.floor(R*s)}
    out = {}
    for a, pa in base.items():
        out[a] = out.get(a, 0) + pa*(1-Q[k])
        for j in range(a): out[j] = out.get(j, 0) + pa*Q[k]/a
    out.pop(0, None); z = sum(out.values()); return {a: v/z for a, v in out.items()}
L = [law(k) for k in range(5)]
pbar = lambda k, eh: sum(q*(1-(1-eh)**a)/(a*eh) for a, q in L[k].items())
rng = np.random.default_rng(1021)
h, tau2 = 0.5, 1.0
th = rng.normal(size=(20000, 5)) * np.sqrt(tau2) / h     # optimum offsets along v (b = h θ)
tr = th @ rho; tp = th @ PI
for eta_s, beta in [(1.0, 0.0), (1.0, 0.5), (0.3, 0.5), (0.1, 0.9)]:
    x = np.zeros(len(th)); xp = x.copy()
    for t in range(200000):
        eta = 0.2/(1+t/20); eh = eta*h
        w = rho*np.array([pbar(k, eh) for k in range(5)]); g = w.sum()*h
        fix = th @ w / w.sum()
        x, xp = x + beta*(x-xp) - eta_s*eta*15.2*g*(x-fix), x
    err = ((h*(x - tp))**2).mean()
    print(f"eta_s={eta_s} beta={beta}: |x_T−θ_ρ| max {np.abs(x-tr).max():.2e}; E|∇F_π(x_T)|² = {err:.5f} "
          f"vs Σ(ρ−π)²τ² = {((rho-PI)**2).sum()*tau2:.5f}")
