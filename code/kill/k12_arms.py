"""Kill tests K1 (coverage: weak devices spend the same FLOPs on full-depth steps) and K2 (availability bias:
Horvitz-Thompson IPW and doubly robust memory+IPW), all on FedNova-unif with a tuned server optimizer.

Cost model (16-64-64-8 MLP, rank-8 cores): a top-layer-only step ≈ 6.2k MAC/sample, a full-depth step ≈ 12.5k,
so a weak client trading `steps` top-only steps for steps//2 full-depth ones keeps its compute budget.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import harness as h
import smallnet as sm


def deep(t, k, steps):                        # K1a: weak clients always full depth, half the steps
    return (max(1, steps // 2), 0) if sm.LOWEST[k] > 0 else (steps, None)


def alt(t, k, steps):                         # K1b: weak clients alternate full-depth / top-only rounds
    return (max(1, steps // 2), 0) if sm.LOWEST[k] > 0 and (t + k) % 2 == 0 else (steps, None)


def ipw_plugin(dr=False):
    """HT/IPW (dr=False) or AIPW (dr=True: memory m_k as outcome model, IPW on the residual y_k - m_k).
    q_k estimated online as (reports_k + 1)/(t + 2); per layer, weights pi_k / sum of pi over clients covering it."""
    cnt = np.zeros(sm.K)
    mem = {}
    cover = {}

    def f(t, reps, raw, present, lr, tau_eff, S):
        for k in reps:
            cnt[k] += 1
            for l in reps[k]:
                cover.setdefault(l, set()).add(k)
        q = (cnt + 1) / (t + 2)
        out = []
        for l in range(sm.L):
            ks = cover.get(l, set())
            if not ks:
                out.append(None)
                continue
            Pi = sum(sm.PI[k] for k in ks)
            g = 0.0
            for k in ks:
                m = mem.get((k, l), 0.0) if dr else 0.0
                g = g + sm.PI[k] / Pi * m
                if k in reps and l in reps[k]:
                    g = g + sm.PI[k] / Pi * (reps[k][l][0] - m) / q[k]
            for k in reps:
                if l in reps[k]:
                    mem[(k, l)] = reps[k][l][0]
            out.append(-lr * tau_eff * g)
        return out
    return f


h.ARMS.update({
    "FedNova+deep": (h.MOM_GRID + h.ADAM_GRID, lambda: dict(method="FedNova-pi", pi="unif", alloc=deep)),
    "FedNova+alt":  (h.MOM_GRID + h.ADAM_GRID, lambda: dict(method="FedNova-pi", pi="unif", alloc=alt)),
    "IPW":          (h.MOM_GRID + h.ADAM_GRID, lambda: dict(method="plugin", pi="unif", plugin=ipw_plugin(False))),
    "DR":           (h.MOM_GRID + h.ADAM_GRID, lambda: dict(method="plugin", pi="unif", plugin=ipw_plugin(True))),
})

if __name__ == "__main__":
    worlds = sys.argv[1].split(",") if len(sys.argv) > 1 else ["S2", "REV"]
    h.main(["FedNova+deep", "FedNova+alt", "IPW", "DR"], worlds, ref="FedNova",
           out=f"results/k12_{'_'.join(worlds)}.json", tag="K1/K2")
