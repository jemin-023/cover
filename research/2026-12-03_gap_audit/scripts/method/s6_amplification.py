"""S6: the single mechanism. Server-applied update of client k (non-naive arms, before momentum/TR):
   -lr*tau_eff*w_k*c_k*y_k  with y_k = -raw_k/(lr*i_k)   =>   applied = A_k * c_k * raw_k,  A_k = w_k*tau_eff/i_k
(exact identity, [derived, Lean pending]); FedAvg-n: applied = (n_k/n(R)) * raw_k, A <= 1.
Distribution of A_k under the GPT-2 schedule (full and demo profiles), and how it depends on the reporter count."""
import sys, numpy as np
sys.path.insert(0, ".")
from sched import schedule, TAU, K
def amp(tau, seeds, world="X"):
    tau_eff = float(np.mean(tau))
    A = {k: [] for k in range(K)}; Amax_by_n = {}; A_round = []
    for s in seeds:
        st, _ = schedule(s, 40, world, "COVER", tau=np.array(tau))
        for t in range(40):
            R = np.nonzero(st[t])[0]
            if len(R) == 0: continue
            a = {k: tau_eff / (len(R) * st[t, k]) for k in R}
            for k in R: A[k].append(a[k])
            m = max(a.values()); Amax_by_n.setdefault(len(R), []).append(m); A_round.append(m)
    return tau_eff, A, Amax_by_n, np.array(A_round)
for name, tau in (("full", TAU), ("demo", [8, 4, 2, 1, 1])):
    te, A, Ab, Ar = amp(tau, range(30000, 32000))
    print(f"{name} profile (tau {list(tau)}, tau_eff {te}):")
    print("  median A_k per client:", [round(float(np.median(A[k])), 3) for k in range(K)],
          " 95th pct:", [round(float(np.percentile(A[k], 95)), 2) for k in range(K)])
    print("  max_k A_k per round by #reporters:", {n: round(float(np.median(v)), 2) for n, v in sorted(Ab.items())},
          " share of rounds with max A >= 4:", round(float((Ar >= 4).mean()), 3))
    print("  FedAvg-n: A_k = n_k/n(R) <= 1 always (no amplification)")
# client 0 vs weak amplification ratio in a 2-reporter round {0, weak with 1 step}
print("\nexample: round with reporters {0 (40 steps), 4 (1 step)}: A_0 = %.3f, A_4 = %.2f (ratio %.0f)" % (15.2 / (2 * 40), 15.2 / 2, 40))
