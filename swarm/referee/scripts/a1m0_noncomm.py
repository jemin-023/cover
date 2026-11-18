"""Referee: A1.M0 parts (a),(b),(d) on NON-commuting heterogeneous-H instances (instances.make, cross-block coupling),
exact M0 COVER, vs A2.M0 exact solver. (d) is a bound here: Z_1/(1-N_1) >= exact lim E||theta-theta_bar||^2."""
import sys, os, itertools, numpy as np
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../prover-3")))
from m0_exact import step_sequences, report_matrices, exact
from instances import make
C = 0.703546
for seed, eta, es, be in [(1001, 0.02, 1.0, 0.5), (1002, 0.04, 1.0, 0.0), (1003, 0.01, 1.0, 0.9)]:
    inst = make(seed, eta=eta, eta_s=es, beta=be, sigma=0.5)
    d, al = inst.d, inst.alpha
    laws = []
    for k in range(5):
        L = []
        for pr, ph in step_sequences(inst, k, "cover", rho=C):
            typ, Gt, V = report_matrices(inst, k, ph, lin=False)
            L.append((pr, Gt[:, :d], V))
        L.append((1 - sum(x[0] for x in L), None, None)); laws.append(L)
    cfgs = []
    for combo in itertools.product(*laws):
        pr = np.prod([c[0] for c in combo]); R = [k for k in range(5) if combo[k][1] is not None]
        if pr <= 0 or not R: continue
        w = inst.pi[R] / inst.pi[R].sum()
        A = sum(wi * combo[k][1] for wi, k in zip(w, R)); b = sum(wi * combo[k][1] @ inst.th[k] for wi, k in zip(w, R))
        Vn = sum(wi ** 2 * combo[k][2] for wi, k in zip(w, R))
        cfgs.append((pr, A, b, Vn, R, w, combo))
    Pt = sum(c[0] for c in cfgs)
    Ab = sum(c[0] * c[1] for c in cfgs) / Pt; bb = sum(c[0] * c[2] for c in cfgs) / Pt
    thb = np.linalg.solve(Ab, bb)
    ex = exact(inst, "cover", lin=False, rho=C)
    lamA, U = np.linalg.eigh(0.5 * (Ab + Ab.T))
    s = 1 + be - al * lamA
    G = U @ np.diag((1 + be) / ((1 - be) * (1 + be - s) * (1 + be + s))) @ U.T
    EEGE = sum(c[0] * (c[1] - Ab).T @ G @ (c[1] - Ab) for c in cfgs) / Pt
    N1 = al ** 2 * np.linalg.norm(EEGE, 2)
    Z1 = al ** 2 * sum(c[0] * ((c[1] @ thb - c[2]) @ G @ (c[1] @ thb - c[2]) + np.trace(G @ c[3])) for c in cfgs) / Pt
    asym = np.abs(Ab - Ab.T).max()
    print(f"seed {seed} eta {eta} beta {be}: |Abar-Abar'|={asym:.1e} thbar err vs A2 {np.abs(thb-ex['mu_th']).max():.1e} | "
          f"(d) bound Z1/(1-N1) = {Z1/(1-N1):.5e} vs exact tr Cov {np.trace(ex['Cov_th']):.5e} (ratio {Z1/(1-N1)/np.trace(ex['Cov_th']):.3f}), N1={N1:.3f}")
