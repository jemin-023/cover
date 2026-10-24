"""Is the staleness variance calibrated? Predicted P (memory + drift) vs realised memory error."""
import numpy as np
import toy_sim as ts
from chorus import ChorusAggregator

seed, T, outage = 0, 400, (150, 250)
h, c = ts.make_problem(seed)
bl = ts.blocks()
x = np.zeros(sum(ts.D_BLOCKS))
present, drop, frac, nseeds = ts.schedule(seed, T, outage, None)
tau_eff = float(ts.PI @ ts.TAU)
agg = ChorusAggregator(ts.D_BLOCKS, ts.PI)
print(f"true curvature^2 of client 4 (top block) = {np.mean(h[4, bl[1]] ** 2):.3f}")
print(f"{'t':>4s} {'q_4':>6s} {'pred var':>9s} {'real err':>9s} {'tau2':>6s} {'lam_4':>6s} {'omega_4':>8s} {'c':>6s}")
for t in range(T):
    lr = 0.02 / (1 + t / 50.0)
    reps = {}
    for k in range(ts.K):
        if not present[t, k]:
            continue
        steps = ts.TAU[k]
        if drop[t, k]:
            steps = int(frac[t, k] * ts.TAU[k])
            if steps == 0:
                continue
        _, rep = ts.local_train(h, c, x, k, steps, lr, nseeds[t, k])
        reps[k] = rep
    xb = [x[s].copy() for s in bl]
    g, diag = agg.aggregate(reps, xb, eta_eff=lr * tau_eff)
    if t in (60, 149, 160, 200, 249, 300, 399):
        s = bl[1]
        g_true = h[4, s] * (x[s] - c[4, s])            # noise-free gradient at the current point
        err = np.sum((agg.m[4][1] - g_true) ** 2) / ts.D_BLOCKS[1]
        pred = agg.P_raw[4, 1] + agg._drift(4, 1, xb[1])
        print(f"{t:4d} {agg.q[4,1]:6.3f} {pred:9.4f} {err:9.4f} {diag['tau2'][1]:6.3f} "
              f"{diag['lam'][4,1]:6.3f} {diag['omega'][4,1]:8.3f} {diag['c'][1]:6.3f}")
    for b, s in enumerate(bl):
        x[s] -= lr * tau_eff * g[b]
