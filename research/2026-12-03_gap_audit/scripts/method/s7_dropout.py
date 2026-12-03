"""S7: dropout scenarios in M0 (exploratory): (a) baseline, (b) strong client 0 absent for rounds 0-9 (early
strong-client dropout: weak-majority rounds become common), (c) all strong clients 0-2 absent for rounds 10-14 (weak-
only stretch), (d) client 0 departs for good at round 15, (e) client 0 absent rounds 10-19 then rejoins.
Per arm: F_pi excess (tail mean), client 0's fixed-point weight omega_0, max ratio of applied-update norm to the running
median (proxy for an early overshoot), and, in weak-only rounds, the cosine of the applied update with the weak
clients' mean pull direction (the TR caps magnitude, not direction)."""
import numpy as np, sys, time
sys.path.insert(0, ".")
import m0sim as M
S = 200
np.set_printoptions(precision=3, suppress=True)
W = M.World(S, 21000)
def jump(out):
    dn = out["stepn"]; T = dn.shape[0]; r = []
    for t in range(2, T):
        med = np.median(dn[max(0, t - 5):t], 0)
        r.append(dn[t] / np.maximum(med, 1e-12))
    return np.percentile(np.max(np.array(r), 0), [50, 90])
scen = {"a baseline": None, "b client0 absent t0-9": [(0, 0, 10)], "c clients0-2 absent t10-14": [(0, 10, 15), (1, 10, 15), (2, 10, 15)],
        "d client0 departs t15": [(0, 15, 40)], "e client0 absent t10-19, rejoins": [(0, 10, 20)]}
for nm, ab in scen.items():
    for arm, kw in (("FedAvg-n", {}), ("COVER-clip", {}), ("COVER-rtr2-r0-clip", {}), ("COVER-clip", dict(acap=1.0))):
        t0 = time.time()
        out = M.run(W, arm, 21001, absent=ab, **kw)
        F1 = W.Fk(out["tail"]); Fpi = (F1.mean(1) - W.Fk(W.thstar).mean(1)).mean()
        om, tot = M.influence(W, arm, 21001, absent=ab, **kw)
        r_, p_ = M.rho(out)
        acc = out["acc_ratio"]; capped = np.nanmean(acc < 1) if np.isfinite(acc).any() else float("nan")
        j50, j90 = jump(out)
        lab = arm + ("-acap1" if kw else "")
        print(f"{nm:34s} {lab:20s} excess F_pi {Fpi:8.3f}  omega {om} (sum {tot:.2f})  |step_t|/median5: p50 {j50:.2f} p90 {j90:.2f}"
              f"  TR capped frac {capped:.3f}  pull {p_}  [{time.time() - t0:.0f}s]", flush=True)
