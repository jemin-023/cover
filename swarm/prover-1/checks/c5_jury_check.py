"""Check the closed-form single-class mean-stability region of M(gamma) with server heavy ball:
P(z) = (z^2-(1+b)z+b)(z-1+lam) + lam*kap*z^2 is Schur stable iff
  (J1) 0 < lam*kap < 2(1+b)(2-lam)   and   (J2) b(1-lam)kap < (1-b)(1-b(1-lam)).
Random parameters, seed 4002; compares with numpy roots."""
import numpy as np
rng = np.random.default_rng(4002)
bad = 0; N = 200000; nst = 0
for _ in range(N):
    b = rng.uniform(0, 0.99); lam = rng.uniform(0.01, 1.0); kap = rng.uniform(0, 1) * rng.choice([0.5, 3, 20, 200])
    c = np.polymul([1, -(1 + b), b], [1, -1 + lam]) + np.array([0, lam * kap, 0, 0])
    st = max(abs(np.roots(c))) < 1
    pred = (0 < lam * kap < 2 * (1 + b) * (2 - lam)) and (b * (1 - lam) * kap < (1 - b) * (1 - b * (1 - lam)))
    nst += st
    if st != pred:
        # tolerate boundary cases
        r = max(abs(np.roots(c)))
        if abs(r - 1) > 1e-6:
            bad += 1
print(f"single-class Jury region: {bad} mismatches in {N} draws ({nst} stable)")
