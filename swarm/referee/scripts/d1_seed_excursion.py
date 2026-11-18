"""Referee D.1 test: D.1's scalar noiseless model (shared direction, x_t = x0/(1+t/20), per-block clip c=2 x median,
uniform pi weights over reporters, heavy ball) evaluated on the ACTUAL LM2 participation schedules of seeds 70-79
(same draws as fedlora.run; see schedule_lm2.py). Peak |e_t|/|e_0| per seed for COVER-clip (rho=.7035) and
COVER-ckpt-clip (rho=.521) at (eta_s,beta)=(1,.5). Observed LM2: COVER-clip blew up on seed 75 (X only);
ckpt-clip on 73, 75, 79; reach-sketch on 75."""
import numpy as np
TAU = np.array([40, 20, 10, 4, 2]); AVAIL = np.array([1, .9, .8, .6, .5]); MID = np.array([0, .05, .1, .3, .3]); T = 40
def sched(seed, rho):
    srng = np.random.default_rng(seed)
    present = srng.random((T, 5)) < AVAIL
    drop, frac = srng.random((T, 5)) < MID, srng.random((T, 5))
    U = np.random.default_rng([seed, 3]).random((T, 5))
    steps = np.zeros((T, 5), int)
    for t in range(T):
        for k in range(5):
            if not present[t, k]: continue
            s = TAU[k] if k < 3 else int(rho * TAU[k] + U[t, k])
            if drop[t, k]: s = int(frac[t, k] * s)
            steps[t, k] = s
    return steps
def peak(steps, x0, es, be, clip=True):
    e, ep, pk = 1.0, 1.0, 1.0
    for t in range(T):
        x = x0 / (1 + t / 20); a = steps[t][steps[t] > 0]
        if len(a) == 0: continue
        ph = (1 - (1 - x) ** a) / a
        if clip: ph = np.minimum(ph, 2 * np.median(ph))
        A = 15.2 * ph.mean()
        e, ep = (1 + be - es * A) * e - be * ep, e
        pk = max(pk, abs(e))
    return pk
for rho, nm in [(0.7035458360522266, "COVER-clip"), (0.521, "COVER-ckpt-clip")]:
    for x0 in (0.5, 1.0, 1.5):
        r = [peak(sched(s, rho), x0, 1.0, 0.5) for s in range(70, 80)]
        print(f"{nm:16s} x0={x0}: peak |e|/|e0| by seed 70..79: " + " ".join(f"{v:.1e}" for v in r) +
              f"  | top seed {70 + int(np.argmax(r))}")
