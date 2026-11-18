"""Counterexample to B.1_proof.md l.188 ("Drop A1 (H unknown) -- the bound remains valid").
Weak client k, scalar lower/top blocks. b_l = s in {-1,+1} (equiprobable), b_t ~ N(0,1) independent of s.
Curvature H_k = [[1, c s],[c s, 1]]: the cross-block term carries the sign of the lower offset (random, b-dependent H).
r as defined in B.1 (sigma-field G without H) = 1, so B.1(a) claims E||grad_l F_pi(theta_hat)||^2 >= pi_k^2 * 1.
A top-only server broadcasts theta_l = 1 then theta_l = 0 (theta_t = 0) and differences the weak client's noiseless
top reports: (H theta)_t - b_t = c s theta_l - b_t, so it learns s = b_l exactly and the floor is beaten (error 0)."""
import numpy as np
rng = np.random.default_rng(1030)
c, n = 0.5, 100000
s = rng.choice([-1.0, 1.0], n); bt = rng.normal(size=n)
rep1 = c * s * 1.0 - bt           # top report at theta = (1, 0)
rep0 = c * s * 0.0 - bt           # top report at theta = (0, 0)
s_hat = np.sign((rep1 - rep0) / c)
print("fraction of lower offsets recovered exactly:", np.mean(s_hat == s))
print("B.1 floor on E(S_l - S_hat)^2 / pi^2 with r computed without H: 1.0;  achieved:", np.mean((s - s_hat) ** 2))
