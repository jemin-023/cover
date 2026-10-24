"""D1: why did equal-compute coverage reach only 7/10 seeds in world L (C1)? Uses C1's per-seed results plus a Thm 7.1
prediction from per-client lower-block gradients at the start point (seeds 10-19, the C1 evaluation seeds).

(a) power: per-world effect size d = mean/sd of the paired F_pi diffs and P(>= 8/10 wins) if each seed wins w.p. Phi(d).
(b) mechanism: the renormalised FedNova lower-block direction errs by e(N) = sum_N pi_k g_k / Pi_N - sum_k pi_k g_k.
    Top-only covers N = {0,1,2}; deep covers {0..4} in S2 but only {0..3} in L after client 4 leaves. Predicted gain ratio
    L/S2 = (|e(012)|^2 - |e(0123)|^2) / |e(012)|^2, averaged over the availability schedule (each round's present set).
"""
import sys
import os
import json
from math import comb, erf, sqrt
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import smallnet as sm


def p_atleast(p, k=8, n=10):
    return sum(comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))


def power():
    d = json.load(open(os.path.join(os.path.dirname(__file__), "..", "results", "confirm_c1.json")))
    R = {(r["world"], r["arm"], r["seed"]): r for r in d["runs"]}
    print("(a) power of the >= 8/10 bar, C1 seeds 10-19 (FedNova+deep - FedNova, F_pi):")
    for w in ("S2", "REV", "O", "L"):
        x = np.array([R[(w, "FedNova+deep", s)]["xent"] - R[(w, "FedNova", s)]["xent"] for s in range(10)])
        dd = -x.mean() / x.std(ddof=1)
        p = 0.5 * (1 + erf(dd / sqrt(2)))
        print(f"  {w:4s} mean {x.mean():+.4f} sd {x.std(ddof=1):.4f} d {dd:.2f} wins {(x < 0).sum()}/10 "
              f"P(win/seed)~{p:.2f} P(>=8/10)~{p_atleast(p):.2f}")


def mechanism(seeds=range(10, 20), T=200):
    print("(b) Thm 7.1 prediction from start-point lower-block gradients (core space, uniform pi):")
    rat, rat_sched = [], []
    for sd in seeds:
        W0, train, test, _ = sm.make_world(sd)
        U, V = sm.core_bases(W0, train, np.random.default_rng(sd + 11))
        core = sm.Core(W0, U, V)
        S = [np.zeros((U[l].shape[1], V[l].shape[1])) for l in range(sm.L)]
        g = np.zeros((sm.K, 2, sm.RANK * sm.RANK))
        for k in range(sm.K):
            _, gr = sm.loss_grads(core.weights(S), *train[k])
            for l in range(2):
                g[k, l] = core.grad(gr[l], l).ravel()
        gpi = g.mean(0)

        def err(N):
            N = list(N)
            return float(np.sum((g[N].mean(0) - gpi) ** 2)) if N else np.nan
        e012, e0123 = err((0, 1, 2)), err((0, 1, 2, 3))
        rat.append((e012 - e0123) / e012)
        present, _, _ = sm.schedule(sd, T, None, (4, 15))
        top, deep_L, deep_S2 = [], [], []
        for t in range(15, T):
            P = [k for k in range(sm.K) if present[t, k]]
            top.append(err([k for k in P if k < 3]))
            deep_L.append(err([k for k in P if k < 4]))
            P2 = [k for k in range(sm.K) if np.random.default_rng(sd * 1000 + t).random() < sm.AVAIL[k]]
            deep_S2.append(err(P2))
        top, deep_L, deep_S2 = (np.nanmean(v) for v in (top, deep_L, deep_S2))
        rat_sched.append((top - deep_L) / (top - deep_S2))
        print(f"  seed {sd}: |e(012)|^2 {e012:.4f}  |e(0123)|^2 {e0123:.4f}  static ratio L/S2 {rat[-1]:.2f}  "
              f"schedule-averaged ratio {rat_sched[-1]:.2f}  (client 4 share of |e(012)|^2 "
              f"{float(np.sum((g[4] - gpi) ** 2)) / 25 / e012:.2f})")
    print(f"  mean static ratio {np.mean(rat):.2f}, schedule-averaged {np.mean(rat_sched):.2f}")


if __name__ == "__main__":
    power()
    mechanism()
