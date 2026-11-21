"""V3b: O3 at x=0.12 with the EXACT mean recursion (expectation over 2e6 (R,a) draws) instead of one literal chain,
plus 8 independent literal chains (vectorised)."""
import numpy as np
rng = np.random.default_rng(7910)
pi = np.full(5, .2); p = np.array([1, .9, .8, .6, .5]); q = np.array([0, .05, .1, .3, .3]); rho = 0.7035458360522266
for x in (0.12, 0.045):
  for trial in range(3):
    N = 2_000_000
    a = np.stack([np.full(N, 40), np.full(N, 20), np.full(N, 10), np.floor(rho*4 + rng.random(N)), np.floor(rho*2 + rng.random(N))], 1).astype(int)
    crash = rng.random((N, 5)) < q; f = rng.random((N, 5))
    a = np.where(crash, np.floor(f*a).astype(int), a); a = np.where(rng.random((N, 5)) < p, a, 0)
    R = a > 0; am = np.maximum(a, 1); phi = np.where(R, (1-(1-x)**am)/(am*x), 0.)
    w = pi*R/np.maximum((pi*R).sum(1, keepdims=True), 1e-12); wp = w*phi
    eps = rng.standard_normal(5); eps -= pi @ eps
    nut = wp.mean(0)/wp.mean(0).sum(); pred = (nut-pi) @ eps
    # literal chains: 8 chains x 250k rounds, gain 0.05, resampling rounds from the pool
    C, T = 8, 250000; e = np.zeros(C); acc = np.zeros(C)
    idx = rng.integers(0, N, size=(T, C))
    for i in range(T):
        W = wp[idx[i]]; e = e - 0.05*(W*(e[:, None]-eps)).sum(1)
        if i >= 25000: acc += e
    m = acc/(T-25000)
    print(f"x={x} trial {trial}: predicted {pred:+.5f}  chains mean {m.mean():+.5f} ± {m.std()/np.sqrt(C):.5f}")
