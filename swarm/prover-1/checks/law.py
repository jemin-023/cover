"""Exact participation / step law of COVER as coded (fedlora.py @ a4d4cbc), GPT-2 constants.
Used by the other prover-1 checks. No randomness here (exact enumeration)."""
import itertools
import numpy as np

K = 5
TAU = np.array([40, 20, 10, 4, 2])
AVAIL = np.array([1.0, 0.9, 0.8, 0.6, 0.5])
MIDDROP = np.array([0.0, 0.05, 0.1, 0.3, 0.3])
PI = np.full(K, 1 / K)
WEAK = [3, 4]
TAU_EFF = float(PI @ TAU)


def c_ratio():
    seq, d, vocab, k, L, R = 128, 768, 50257, 2, 12, 8
    def macs(full):
        lin = 12 * d * d
        fwd_layer = lin + 2 * seq * d + R * (3 * d + d + d + d + d + 4 * d)
        bwd_layer = lin + 4 * seq * d + 2 * R * (3 * d + d + d + d + d + 4 * d)
        fwd = L * fwd_layer + d * vocab
        return fwd + d * vocab + (L if full else k) * bwd_layer
    return macs(False) / macs(True)


RHO = c_ratio()


def step_law(k, arm="COVER", rho=RHO):
    """dict a -> P(client k reports with a steps), a >= 1; P(no report) = 1 - sum."""
    if arm == "COVER" and k in WEAK:
        x = rho * TAU[k]
        lo = int(np.floor(x)); fr = x - lo
        alloc = {lo: 1 - fr, lo + 1: fr}
    else:
        alloc = {int(TAU[k]): 1.0}
    law = {}
    for s, ps in alloc.items():
        if s == 0:
            continue
        # no crash
        law[s] = law.get(s, 0) + AVAIL[k] * ps * (1 - MIDDROP[k])
        # crash: a = floor(f s), f ~ U(0,1): P(a=j) = 1/s, j = 0..s-1
        for j in range(1, s):
            law[j] = law.get(j, 0) + AVAIL[k] * ps * MIDDROP[k] / s
    return law


def report_prob(k, arm="COVER"):
    return sum(step_law(k, arm).values())


def configs(arm="COVER", clients=range(K)):
    """Enumerate all (R, a) configurations: yields (prob, dict k->a) over the given clients."""
    clients = list(clients)
    per = []
    for k in clients:
        law = step_law(k, arm)
        opts = [(None, 1 - sum(law.values()))] + list(law.items())
        per.append(opts)
    for combo in itertools.product(*per):
        p = 1.0
        rep = {}
        for k, (a, pa) in zip(clients, combo):
            p *= pa
            if a is not None:
                rep[k] = a
        if p > 0:
            yield p, rep


def omega(arm="COVER"):
    """omega_k = E[1/(pi_k + pi(R_-k))] (R_-k: reporters other than k)."""
    q = np.array([report_prob(k, arm) for k in range(K)])
    om = np.zeros(K)
    for k in range(K):
        others = [j for j in range(K) if j != k]
        for mask in itertools.product([0, 1], repeat=K - 1):
            p = np.prod([q[j] if m else 1 - q[j] for j, m in zip(others, mask)])
            om[k] += p / (PI[k] + sum(PI[j] for j, m in zip(others, mask) if m))
    return q, om


if __name__ == "__main__":
    print(f"rho = {RHO:.6f}, tau_eff = {TAU_EFF}")
    for arm in ["COVER", "top"]:
        q, om = omega(arm)
        nu = PI * q * om
        print(arm, "q =", np.round(q, 4), "omega =", np.round(om, 4), "nu =", np.round(nu, 4), "sum nu", nu.sum().round(4))
        for k in range(K):
            law = step_law(k, arm)
            print("  k", k, {a: round(p, 4) for a, p in sorted(law.items())})
    print("amplification tau_eff/a:", {a: round(TAU_EFF / a, 3) for a in [1, 2, 3, 4, 10, 20, 40]})
    # probability that R = {0, k} for a weak k (clip never binds at c=2)
    tot = 0
    for p, rep in configs("COVER"):
        if len(rep) == 2 and any(k in rep for k in WEAK):
            tot += p
    print("P(|R|=2 containing a weak client) per round =", round(tot, 5))
    pr = {n: 0.0 for n in range(K + 1)}
    for p, rep in configs("COVER"):
        pr[len(rep)] += p
    print("law of |R| under COVER:", {n: round(v, 4) for n, v in pr.items()})
