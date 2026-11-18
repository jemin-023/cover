"""Referee: tightness of A1.M0 (b) bound on B_fp vs the exact fixed-point bias (A2 solver), exact M0 COVER."""
import sys, os, numpy as np
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../prover-3")))
from m0_exact import step_sequences, exact
from instances import make
from check_C4 import adv_instance
import itertools
C = 0.703546
def bound(inst):
    K = inst.K; Lam = max(np.linalg.eigvalsh(inst.H[k]).max() for k in range(K)); eta = inst.eta
    laws = [[(pr, sum(n for _, n in ph)) for pr, ph in step_sequences(inst, k, "cover", rho=C)] for k in range(K)]
    q = np.array([sum(p for p, _ in L) for L in laws])
    # omega_k = E[1/(pi_k + pi(R_-k))], R_-k independent reporters
    om = np.zeros(K)
    for k in range(K):
        oth = [j for j in range(K) if j != k]
        for bits in itertools.product([0, 1], repeat=K - 1):
            pr = np.prod([q[j] if b else 1 - q[j] for j, b in zip(oth, bits)])
            om[k] += pr / (inst.pi[k] + sum(inst.pi[j] for j, b in zip(oth, bits) if b))
    nu = inst.pi * q * om
    ca = lambda a: (1 - (1 - eta * Lam) ** a) / (a * eta * Lam)
    klo = min(om[k] * sum(p * ca(a) for p, a in laws[k]) for k in range(K))
    dl = np.array([sum(p * min(1, (a - 1) * eta * Lam / 2) for p, a in laws[k]) for k in range(K)])
    g = np.array([inst.H[k] @ (inst.thstar - inst.th[k]) for k in range(K)])
    zeta = np.sqrt(sum(inst.pi[k] * g[k] @ g[k] for k in range(K)))
    chi2 = sum((nu - inst.pi) ** 2 / inst.pi)
    mu = np.linalg.eigvalsh(inst.Hpi).min()
    B = (np.sqrt(chi2) * zeta + sum(inst.pi * om * dl * np.linalg.norm(g, axis=1))) ** 2 / (2 * klo ** 2 * mu)
    return B, nu, klo
for nm, inst in [("make(1001) eta=.02", make(1001, eta=0.02, eta_s=1.0, beta=0.5)),
                 ("make(1002) eta=.05", make(1002, eta=0.05, eta_s=1.0, beta=0.5)),
                 ("ADV lam0=3", adv_instance(3.0, 0.3)[0]), ("ADV lam0=0.3", adv_instance(0.3, 0.3)[0])]:
    B, nu, klo = bound(inst); ex = exact(inst, "cover", lin=False, rho=C)
    print(f"{nm:20s} B_fp bound {B:.4e}  exact bias2 {ex['bias2']:.4e}  ratio {B/ex['bias2']:.1f}  kappa_lo {klo:.3f}  nu {np.round(nu,3)}")
