"""Referee: A1.M0 (prover-1, Lyapunov) vs A2.M0 (prover-3, exact recursion) on a commuting instance (H_k = lam_k I:
the referee's adversarial-curvature instance), exact M0 with drift, COVER unclipped, constant eta.
A1 (b): theta_bar formula; A1 (d) commuting case: E e^2 = a^2 g1 E zeta^2 / (1 - a^2 g1 Var A) per direction (claimed exact).
A2: m0_exact.exact (exact stationary second moments)."""
import sys, os, itertools, numpy as np
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../prover-3")))
from m0_exact import step_sequences, exact
from check_C4 import adv_instance
C = 0.703546
for lam0, sig, eta_mult, beta in [(3.0, 0.3, 1, 0.9), (0.3, 0.3, 1, 0.9), (3.0, 1.0, 3, 0.5), (5.0, 0.5, 5, 0.0)]:
    inst, _, _, _ = adv_instance(lam0, sig)
    inst.eta *= eta_mult; inst.beta = beta; inst.alpha = inst.eta_s * inst.eta * inst.tau
    lam = np.array([inst.H[k][0, 0] for k in range(5)]); th = inst.th[:, 0]; eta, al, be = inst.eta, inst.alpha, inst.beta
    laws = []
    for k in range(5):
        L = [(pr, sum(n for _, n in ph)) for pr, ph in step_sequences(inst, k, "cover", rho=C)]
        L.append((1 - sum(p for p, _ in L), 0)); laws.append(L)
    def m(k, a): return (1 - (1 - eta * lam[k]) ** a) / (eta * a)
    def v(k, a): return sig ** 2 / a ** 2 * sum((1 - eta * lam[k]) ** (2 * j) for j in range(a))
    cfgs = []
    for combo in itertools.product(*laws):
        pr = np.prod([c[0] for c in combo]); R = [k for k in range(5) if combo[k][1] > 0]
        if pr <= 0 or not R: continue
        w = {k: inst.pi[k] / inst.pi[R].sum() for k in R}
        cfgs.append((pr, R, w, {k: combo[k][1] for k in R}))
    Ptot = sum(c[0] for c in cfgs)
    Abar = sum(pr * sum(w[k] * m(k, a[k]) for k in R) for pr, R, w, a in cfgs) / Ptot
    bbar = sum(pr * sum(w[k] * m(k, a[k]) * th[k] for k in R) for pr, R, w, a in cfgs) / Ptot
    thb = bbar / Abar
    EA2 = sum(pr * sum(w[k] * m(k, a[k]) for k in R) ** 2 for pr, R, w, a in cfgs) / Ptot
    Ez2 = sum(pr * (sum(w[k] * m(k, a[k]) * (thb - th[k]) for k in R) ** 2 + sum(w[k] ** 2 * v(k, a[k]) for k in R))
              for pr, R, w, a in cfgs) / Ptot
    VarA = EA2 - Abar ** 2
    s = 1 + be - al * Abar
    g1 = (1 + be) / ((1 - be) * (1 + be - s) * (1 + be + s))
    N1 = al ** 2 * g1 * VarA
    Ee2 = al ** 2 * g1 * Ez2 / (1 - N1)
    Hpi = inst.pi @ lam; ths = inst.thstar[0]
    a1 = 2 * 0.5 * Hpi * (Ee2 + (thb - ths) ** 2)
    ex = exact(inst, "cover", lin=False, rho=C)
    print(f"lam0={lam0} sig={sig} eta={eta:.4f} beta={be}: thbar A1 {thb:.6f} vs A2 {ex['mu_th'][0]:.6f} | "
          f"var A1(d) {2*0.5*Hpi*Ee2:.6e} vs A2 {ex['var']:.6e} | excess A1 {a1:.6e} vs A2 {ex['excess']:.6e} | N1={N1:.3f} "
          f"(P(R empty)={1-Ptot:.1e})")
