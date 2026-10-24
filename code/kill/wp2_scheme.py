"""WP2: the final recommended scheme as one system, its guarded-borrowing component, and every baseline.

FINAL = FFA-LoRA adapters (A = gradient-SVD basis, frozen; only B trained: `sm.ADAPTER = "ffa"`)
      + FedNova-uniform weighting + tuned server optimizer (momentum or Adam, chosen on seeds 100-102)
      + equal-compute coverage: each weak device runs s//2 full-depth steps instead of s top-only steps
      + guarded cross-block borrowing for weak devices that cannot go full depth (memory-bound, world M):
        their missing lower blocks are predicted from their top-block offset, but only while the map's
        cross-fitted R^2 > 0.
Parts:
  a) guard test on the C1 testbed (core adapter): `python kill/wp2_scheme.py guard`
  b) full-scheme table (FFA adapter), worlds S2 REV S1 O L, then world M: `python kill/wp2_scheme.py table`
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import harness as h
import smallnet as sm
import k12_arms
from k10_offset import ofs_plugin, ridge_map, loo_r2

if os.environ.get("WP2_ADAPTER") == "ffa" or (len(sys.argv) > 1 and sys.argv[1] in ("table", "m2")):
    sm.ADAPTER = "ffa"                       # module level, so pool workers (forkserver) import it too


def deep_mem(t, k, steps):
    """Equal-compute coverage for every weak device that can hold full-depth activations."""
    if sm.LOWEST[k] > 0 and k not in h.MEMBOUND:
        return max(1, steps // 2), 0
    return steps, None


def no_weak(t, k, steps):
    """Counterfactual for R2: the weak devices do not take part at all."""
    return (0, None) if sm.LOWEST[k] > 0 else (steps, None)


def nova_ck_plugin(alpha=0.2, guard=True, lam=0.02):
    """FedNova (pi-weighted mean of the step-normalised reports covering each block) plus cross-block borrowing:
    a present client that reports the top block but not block l contributes ybar_l + A_l b_top to block l, where b are
    EMA offsets (report minus that round's FedNova mean) and A_l is the ridge map fitted on the clients that have
    offsets in both blocks. guard: borrow only while the cross-fitted R^2 of A_l is > 0. No memory of absent clients."""
    b = {}
    top = sm.L - 1

    def f(t, reps, raw, present, lr, tau_eff, S):
        ybar = {}
        for l in range(sm.L):
            P = [k for k in reps if l in reps[k]]
            if not P:
                continue
            ybar[l] = sum(sm.PI[k] * reps[k][l][0] for k in P) / sum(sm.PI[k] for k in P)
            for k in P:
                r = reps[k][l][0] - ybar[l]
                b[(k, l)] = r if (k, l) not in b else b[(k, l)] + alpha * (r - b[(k, l)])
        out = []
        for l in range(sm.L):
            if l not in ybar:
                out.append(None)
                continue
            P = [k for k in reps if l in reps[k]]
            num, den = sum(sm.PI[k] * reps[k][l][0] for k in P), sum(sm.PI[k] for k in P)
            weak = [k for k in reps if top in reps[k] and l not in reps[k]] if l != top else []
            J = [j for j in range(sm.K) if (j, top) in b and (j, l) in b]
            if weak and len(J) >= 2:
                Xs, Zs = [b[(j, top)] for j in J], [b[(j, l)] for j in J]
                if not guard or loo_r2(Xs, Zs, lam) > 0:
                    pred = ridge_map(Xs, Zs, lam)
                    for k in weak:
                        num = num + sm.PI[k] * (ybar[l] + pred(b[(k, top)]))
                        den += sm.PI[k]
            out.append(-lr * tau_eff * num / den)
        return out
    return f


def ck_deep_plugin():
    """FINAL's aggregator: FedNova + guarded borrowing (borrowing is inert when every weak device runs deep)."""
    return nova_ck_plugin(0.2, True)


G = h.MOM_GRID + h.ADAM_GRID
NONE = [("mom", 1.0, 0.0)]                   # no server optimizer: naive averaging
h.ARMS.update({
    # guard test (C1 testbed)
    "OFS+CKg a.2": (G, lambda: dict(method="plugin", pi="unif", plugin=ofs_plugin(0.2, True, True, guard=True))),
    "OFS a.2 prec": (G, lambda: dict(method="plugin", pi="unif", plugin=ofs_plugin(0.2, True))),
    "NovaCK":      (G, lambda: dict(method="plugin", pi="unif", plugin=nova_ck_plugin(0.2, False))),
    "NovaCKg":     (G, lambda: dict(method="plugin", pi="unif", plugin=nova_ck_plugin(0.2, True))),
    # full-scheme table
    "FedAvg-n naive":    (NONE, lambda: dict(method="FedAvg-n", pi="data")),
    "FedAvg-unif naive": (NONE, lambda: dict(method="FedAvg-unif", pi="unif")),
    "FINAL":       (G, lambda: dict(method="plugin", pi="unif", plugin=ck_deep_plugin(), alloc=deep_mem)),
    "FINAL-noCK":  (G, lambda: dict(method="FedNova-pi", pi="unif", alloc=deep_mem)),
    "FINAL-cap":   (G, lambda: dict(method="FedNova-pi", pi="cap", alloc=deep_mem)),
    "NoWeak":      (G, lambda: dict(method="FedNova-pi", pi="unif", alloc=no_weak)),
    # optional worst-client mode for memory-bound devices (WP2a: borrowing acts only with OFS's memory)
    "FINAL-OFSg":  (G, lambda: dict(method="plugin", pi="unif", plugin=ofs_plugin(0.2, True, True, guard=True),
                                    alloc=deep_mem)),
})

if __name__ == "__main__":
    part = sys.argv[1]
    if part == "guard":
        h.main(["OFS+CK a.2", "OFS+CKg a.2", "OFS a.2 prec", "NovaCK", "NovaCKg"], ["S2", "REV", "O", "L"],
               ref="FedNova", seed0=40, out="results/wp2_guard.json", tag="WP2a guard")
    elif part == "table":
        os.environ["WP2_ADAPTER"] = "ffa"    # inherited by the forkserver, which starts with the first Pool
        h.main(["FedAvg-n naive", "FedAvg-unif naive", "FedAdam", "A5", "MIFA", "CHORUS", "FINAL", "FINAL-cap",
                "NoWeak"], ["S2", "REV", "S1", "O", "L"], ref="FedNova", seed0=40, out="results/wp2_table.json",
               tag="WP2b full scheme (FFA)")
        h.main(["FINAL", "FINAL-noCK", "NovaCKg", "FedAvg-n naive", "A5", "MIFA", "CHORUS"], ["M"],
               ref="FedNova", seed0=40, out="results/wp2_table_M.json", tag="WP2b world M (FFA)")
    elif part == "m2":
        os.environ["WP2_ADAPTER"] = "ffa"
        h.main(["FINAL-OFSg", "FINAL-noCK"], ["M"], ref="FedNova", seed0=40, out="results/wp2_table_M2.json",
               tag="WP2b world M, worst-client mode (FFA)")
