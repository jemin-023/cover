"""Theorem T1 check, done properly: the formula is for the MEAN iterate. One fixed world (same th_k in every chain),
noiseless, constant lr; E[theta_T] estimated by the chain average; compare F(E theta) - F* with the closed form."""
import numpy as np
from qsim import GPT2, World, run, rule_cover
from check_tilt import omega
import qsim
pi = GPT2["pi"]
w = World("X", 4000, 5002)
w.th[:] = w.th[0:1]; w.h[:] = w.h[0:1]
w.thstar[:] = w.thstar[0:1]; w.Fstar = w.F(w.thstar)
cap = {}
orig = qsim.run
def run_mean(world, rule, **kw):
    # re-implement the final readout: we need the chain-mean theta; monkeypatch World.F to capture theta
    store = []
    F0 = world.F
    def F(th):
        store.append(th.copy()); return F0(th)
    world.F = F
    r = orig(world, rule, **kw)
    world.F = F0
    return np.mean(store[-1], 0), r
for lr in (0.02, 0.08, 0.2):
    for alloc in ("cover", "top"):
        x = lr * 0.6
        if alloc == "cover":
            _, _, om = omega(x, "cover")
            thpred = (om[:, None] * w.th[0]).sum(0)
        else:  # top-only: coordinate 0 (top) uses all clients; coordinate 1 (low) uses strong clients only
            _, _, om0 = omega(x, "top")
            c2 = dict(GPT2); c2["K"] = 3; c2["pi"] = np.full(3, 0.2); c2["p"] = GPT2["p"][:3]; c2["q"] = GPT2["q"][:3]
            c2["s"] = GPT2["s"][:3]; c2["weak"] = np.zeros(3, bool)
            _, _, om1 = omega(x, "top", c2)
            thpred = np.array([(om0 * w.th[0][:, 0]).sum(), (om1 * w.th[0][:3, 1]).sum()])
        Epred = 0.5 * 0.6 * np.sum((thpred - w.thstar[0]) ** 2)
        mth, r = run_mean(w, rule_cover, alloc=alloc, lr0=lr, decay=1e12, eta_s=0.3, beta=0.0, T=800,
                          evals=(800,), noise_scale=0.0, seed=4)
        Emc = 0.5 * 0.6 * np.sum((mth - w.thstar[0]) ** 2)
        print(f"lr={lr} {alloc:5s} predicted theta_bar={np.round(thpred,4)} MC mean={np.round(mth,4)}  "
              f"F(mean)-F*: pred {Epred:.5f}  MC {Emc:.5f}")
