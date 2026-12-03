"""Numeric check of theory.md section 2 (R2-R4) and a nested-rank toy. Seeds 400-409 (D4 block; toy only)."""
import numpy as np

def excess_sim(I, pi, sig2, tau2, h, gam, nworld=4000, T=3000, burn=1000, seed=400):
    """Monte Carlo stationary excess E[F_pi - F_pi*] in one direction; I = boolean mask of included clients."""
    rng = np.random.default_rng(seed)
    K = len(pi)
    w = np.where(I, pi, 0.0); w = w / w.sum()
    o = rng.normal(0, np.sqrt(tau2), (nworld, K))
    thk = o                                   # c = 0 w.l.o.g.
    ths = thk @ pi
    th = np.zeros(nworld); acc = np.zeros(nworld); n = 0
    sd = np.sqrt(sig2)
    for t in range(T):
        xi = rng.normal(0, 1, (nworld, K)) * sd
        y = h * (th[:, None] - thk) + xi
        th = th - gam * (y * w).sum(1)
        if t >= burn:
            acc += (th - ths) ** 2; n += 1
    return 0.5 * h * acc.mean() / n         # F_pi - F_pi* = h/2 (theta - theta*)^2

def excess_formula(I, pi, sig2, tau2, h, gam):
    w = np.where(I, pi, 0.0); w = w / w.sum()
    c = gam / (h * (2 - gam * h))
    return 0.5 * h * (tau2 * ((w - pi) ** 2).sum() + c * (w ** 2 * sig2).sum())

def rule_include(K, S, sw2, ss2, tau2, h, gam):
    c = gam / (h * (2 - gam * h))
    return sw2 < (K / S) * tau2 / c + (1 + K / S) * ss2

K, S = 5, 3
pi = np.full(K, 1 / K)
weak = np.array([0, 0, 0, 1, 1], bool)
allI = np.ones(K, bool)
h, gam = 1.0, 0.3
s1 = 1.0
sig2 = np.where(weak, s1 / 1.4, s1 / 40)   # per-step noise / steps run (COVER: weak ~1.4-2.8 steps, strong 10-40)
print("Part 1: Monte Carlo vs formula (R3), and the (R4) decision")
print(f"{'tau2':>7} {'excl sim':>9} {'excl frm':>9} {'incl sim':>9} {'incl frm':>9} {'better(sim)':>11} {'rule':>6}")
ok = True
for i, tau2 in enumerate([0.0, 0.002, 0.01, 0.02, 0.05, 0.2]):
    es, ef = excess_sim(~weak, pi, sig2, tau2, h, gam, seed=400 + i), excess_formula(~weak, pi, sig2, tau2, h, gam)
    is_, if_ = excess_sim(allI, pi, sig2, tau2, h, gam, seed=400 + i), excess_formula(allI, pi, sig2, tau2, h, gam)
    r = rule_include(K, S, sig2[weak][0], sig2[~weak][0], tau2, h, gam)
    better = "incl" if is_ < es else "excl"
    ok &= abs(es / ef - 1) < 0.05 and abs(is_ / if_ - 1) < 0.05 and ((if_ < ef) == r)
    print(f"{tau2:7.3f} {es:9.5f} {ef:9.5f} {is_:9.5f} {if_:9.5f} {better:>11} {('incl' if r else 'excl'):>6}")
c = gam / (h * (2 - gam * h))
tau_star = (sig2[weak][0] - (1 + K / S) * sig2[~weak][0]) * c * S / K
print(f"threshold tau2* = {tau_star:.5f} (include iff tau2 > tau2*); formula/sim within 5% and rule == formula: {ok}")

print("\nPart 2: nested rank toy. R = 8 directions; weak clients report the first r_w; total excess = sum over directions.")
R = 8
profiles = {"aligned (heterogeneity in leading directions)": 0.2 * 0.5 ** np.arange(R),
            "flat": np.full(R, 0.2 * 0.5 ** 3),
            "misaligned (heterogeneity in trailing directions)": 0.2 * 0.5 ** np.arange(R)[::-1],
            "IID (tau2 = 0)": np.zeros(R)}
for name, t2 in profiles.items():
    rows = []
    for rw in range(R + 1):
        tot_f = sum(excess_formula(allI if j < rw else ~weak, pi, sig2, t2[j], h, gam) for j in range(R))
        rows.append(tot_f)
    best = int(np.argmin(rows))
    rule_rw = [rule_include(K, S, sig2[weak][0], sig2[~weak][0], t2[j], h, gam) for j in range(R)]
    print(f"  {name}: excess by r_w 0..{R} = " + " ".join(f"{v:.4f}" for v in rows))
    print(f"     best r_w = {best} (upload {best}/{R} of COVER), COVER r_w=8 excess {rows[-1]:.4f}, best {rows[best]:.4f}; "
          f"rule includes directions {[j for j in range(R) if rule_rw[j]]}")
# Monte Carlo spot check of part 2 for the aligned profile at r_w = 3 and 8
t2 = profiles["aligned (heterogeneity in leading directions)"]
for rw in (3, 8):
    sim = sum(excess_sim(allI if j < rw else ~weak, pi, sig2, t2[j], h, gam, nworld=2000, T=2000, burn=700, seed=409) for j in range(R))
    frm = sum(excess_formula(allI if j < rw else ~weak, pi, sig2, t2[j], h, gam) for j in range(R))
    print(f"  MC check aligned r_w={rw}: sim {sim:.4f} formula {frm:.4f}")
