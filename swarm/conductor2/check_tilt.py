"""Check of Theorem T1 (exact mean fixed point of COVER / FedNova-uniform in common-H M0):
   omega_k(h) = nu_k * phibar_k(eta h) / sum_j (...),  nu_k = E[1{k in R} pi_k / pi(R)],
   phibar_k(x) = E[phi_{a_k}(x) | a_k > 0],  phi_a(x) = (1 - (1-x)^a) / (a x).
   Predicted excess at the fixed point (RE average, per coordinate d): tau_d^2/(2h) * ||omega - pi||^2.
Compared with a literal noiseless MC run at constant lr (T = 600 rounds, last 100 averaged)."""
import itertools, numpy as np
from qsim import GPT2, World, run, rule_cover

def step_law(k, alloc, c=GPT2):
    """law of executed steps a_k (including 0 = absent/failed) for client k."""
    s, p, q, rho = c["s"][k], c["p"][k], c["q"][k], c["rho"]
    if c["weak"][k] and alloc == "cover":
        base = rho * s; m = int(np.floor(base)); f = base - m
        plan = [(m, 1 - f), (m + 1, f)]
    else:
        plan = [(s, 1.0)]
    law = {0: 1 - p}
    for a, pr in plan:
        if pr <= 0: continue
        law[a] = law.get(a, 0) + p * pr * (1 - q)
        for j in range(a):                       # crash: floor(f a), f ~ U(0,1) -> j w.p. 1/a
            law[j] = law.get(j, 0) + p * pr * q / a
    return law

def phi(a, x):
    return 1.0 if abs(x) < 1e-15 else (1 - (1 - x) ** a) / (a * x)

def omega(x, alloc="cover", c=GPT2):
    K, pi = c["K"], c["pi"]
    laws = [step_law(k, alloc, c) for k in range(K)]
    prep = np.array([1 - L.get(0, 0) for L in laws])
    phib = np.array([sum(pr * phi(a, x) for a, pr in L.items() if a > 0) / prep[k] for k, L in enumerate(laws)])
    nu = np.zeros(K)
    for Rset in itertools.product([0, 1], repeat=K):
        Rv = np.array(Rset, bool)
        if not Rv.any(): continue
        P = np.prod(np.where(Rv, prep, 1 - prep))
        nu += P * np.where(Rv, pi / pi[Rv].sum(), 0)
    m = nu * phib
    return nu, phib, m / m.sum()

if __name__ == "__main__":
    pi = GPT2["pi"]
    print("nu (participation tilt, COVER law):", np.round(omega(0.0)[0], 4), " sum", omega(0.0)[0].sum().round(4))
    for x in (0.0, 0.01, 0.048, 0.12):
        nu, pb, om = omega(x)
        print(f"eta*h={x:5.3f} phibar={np.round(pb,3)} omega={np.round(om,3)} ||omega-pi||^2={np.sum((om-pi)**2):.4f}")
    # literal check at constant lr (no decay), noiseless, X world, h = 0.6
    for lr in (0.02, 0.08, 0.2):
        x = lr * 0.6
        nu, pb, om = omega(x)
        t2 = np.array([0.0385, 0.9746])
        pred = (t2 / (2 * 0.6)).sum() * np.sum((om - pi) ** 2)
        w = World("X", 3000, 5001)
        r = run(w, rule_cover, alloc="cover", lr0=lr, decay=1e12, eta_s=0.5, beta=0.0, T=600,
                evals=tuple(range(500, 601, 10)), noise_scale=0.0, seed=3)
        print(f"lr={lr}: predicted fixed-point excess {pred:.5f}   literal MC (noiseless, T=600) {r['metric']:.5f} ± {r['se']:.5f}")
