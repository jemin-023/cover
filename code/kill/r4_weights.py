"""R4: who does each aggregation rule actually optimise for, per block? Effective objective weights from Thm 2 of
02_math/02 (w_k ∝ E[p_k I_k / sum_j p_j I_j] x progress factor), by Monte Carlo over the small net's availability and
mid-round-crash schedule (smallnet.schedule; 20 x 200 rounds). No training involved.

progress factor: FedAvg moves by tau_k raw steps and drops crashed clients; FedNova-type rules normalise by the steps a
client actually ran (a crashed client with >= 1 step still counts). Lower blocks exclude top-only clients.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import smallnet as sm
import harness as h
from plan_check import cap_weights


def eff_weights(rule, world, block, seeds=range(20), T=200):
    h.setup(world)
    tot = np.zeros(sm.K)
    for sd in seeds:
        present, drop, frac = sm.schedule(sd, T, *[x for x in (h.WORLDS[world].get("outage"),)],
                                          h.WORLDS[world].get("depart"))
        for t in range(T):
            steps = sm.TAU.astype(float).copy()
            deep = rule.endswith("deep")
            weak = np.array([sm.LOWEST[k] > 0 for k in range(sm.K)])
            if deep:
                steps[weak] = np.maximum(1, steps[weak] // 2)
            run = np.where(drop[t], np.floor(frac[t] * steps), steps)
            ok = present[t] & (run >= 1)
            if rule.startswith("FedAvg"):
                ok = present[t] & ~drop[t]
            if block == "low" and not deep:
                ok = ok & ~weak
            if rule == "FedAvg-n":
                p, prog = sm.N_FRAC, steps
            elif rule == "FedAvg-unif":
                p, prog = np.full(sm.K, 0.2), steps
            elif rule.startswith("A5"):
                p, prog = cap_weights(sm.N_FRAC, 1.5), np.ones(sm.K)
            else:
                p, prog = np.full(sm.K, 0.2), np.ones(sm.K)
            if ok.any():
                tot += np.where(ok, p, 0) / np.sum(p[ok]) * prog
    return tot / tot.sum()


if __name__ == "__main__":
    rules = ["FedAvg-n", "FedAvg-unif", "A5", "FedNova", "FedNova+deep"]
    print("effective objective weight per client (clients 0-4; uniform target = 0.20 each)")
    for world in ("S2", "REV"):
        print(f"\n== world {world}: data shares {np.round(sm.N_FRAC, 2)}, steps {sm.TAU if world == 'S2' else sm.TAU[::-1]}, "
              f"weak (top-only) clients {[k for k in range(sm.K) if (sm.LOWEST if world == 'S2' else sm.LOWEST[::-1])[k] > 0]}")
        for rule in rules:
            for block in ("top", "low"):
                w = eff_weights(rule, world, block)
                print(f"  {rule:13s} {block:3s} block: " + " ".join(f"{x:.3f}" for x in w)
                      + f"   data-rich client 0: {w[0]:.3f}   weak clients: {w[[k for k in range(sm.K) if sm.LOWEST[k] > 0]].sum():.3f}")
