"""Reproduce fedlora.run's participation/step schedule for COVER (no GPU) and summarise early amplified reports per seed."""
import numpy as np
TAU = np.array([40, 20, 10, 4, 2]); AVAIL = np.array([1, .9, .8, .6, .5]); MID = np.array([0, .05, .1, .3, .3])
RHO = 0.7035458360522266; T = 40
for seed in range(70, 80):
    srng = np.random.default_rng(seed)
    present = srng.random((T, 5)) < AVAIL
    drop, frac = srng.random((T, 5)) < MID, srng.random((T, 5))
    U = np.random.default_rng([seed, 3]).random((T, 5))
    steps = np.zeros((T, 5), int)
    for t in range(T):
        for k in range(5):
            if not present[t, k]: continue
            s = TAU[k] if k < 3 else int(RHO * TAU[k] + U[t, k])
            if drop[t, k]: s = int(frac[t, k] * s)
            steps[t, k] = s
    one = [(t, k) for t in range(10) for k in (3, 4) if steps[t, k] == 1]
    lr = 0.2 / (1 + np.arange(T) / 20)
    # amplification-weighted early load: sum over t<10 of lr_t*15.2/a * (1/|R|) for weak 1-2 step reports
    load = sum(lr[t] * 15.2 / steps[t, k] / max(1, (steps[t] > 0).sum()) for t in range(10) for k in (3, 4) if steps[t, k] > 0)
    print(seed, "1-step weak reports t<10:", one, f" early weak load {load:.3f}", " |R| t<10:", (steps[:10] > 0).sum(1).tolist())
