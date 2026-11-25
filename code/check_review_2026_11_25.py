"""Code-vs-math conformance after the 2026-11-25 Lean review (lean/REVIEW_2026-11-25.md, AUDIT_DISCREPANCIES §H).

Checks that the formulas the experiment code implements agree with the Lean-verified statements, and shows in the
code's own sampler what the corrected claims mean.
  A  dq_weights (code/kill/dfc_smallnet.py)           = Thm DQ1 w*: sum 1, equals CHORUS omega (J = all), unique
                                                        minimiser (DataQuantity.dq_unique), antitone in own v_k
                                                        (dq_mono_own)
  B  pooled_tau2_exact (swarm/optim/osim.py)          = K1 step 5 / DQ1d estimator: unbiased BEFORE truncation
                                                        (tau_unbiased); biased low by exactly q if V lacks the drift
                                                        (tau_bias_eq_q); zero denominator iff one reporter
                                                        (ReviewDrift.one_sub_sq_eq_zero_iff)
  C  Prop W 'baw' weights (swarm/bayes/bsim.py:199-206, copied) = O6(b) unique minimiser (ReviewOptim.propW_minimiser)
  D  Kalman memory recursion (dfc_smallnet.py:327-336 + "+q" prediction, copied): steady-state gain at
     q = 0.5 s2 with 5 equal reporters is (sqrt185-5)/16 = 0.5376, not 0.5 (ReviewDrift.k05_gain)
  E  -rr sampler (dfc_smallnet.py:195-202, copied): report noise sum_j c_j xbar_j with c_j = (1-x)^(a-1-j)/a.
     WOR <= WR for x = eta*h <= 1 (cpath_dq2); WOR > WR possible for 1 < x < 2 (dq2_counterexample)
  F  O2(c) cap n_eff <= (2-x)/x at the GPT-2 per-step lr*h values measured in code/results/lm/curvature_X_seed100
     (fails iff a odd for x in (1,2): ReviewOptim.cap_fails_iff_odd)
Run: python code/check_review_2026_11_25.py  (needs numpy, scipy). Output: code/results/check_review_2026_11_25.txt
"""
import os
import sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, p) for p in ("code/kill", "code", "swarm/optim", "swarm/bayes", "swarm/robust")]
from dfc_smallnet import dq_weights  # noqa: E402
from osim import pooled_tau2_exact  # noqa: E402

OUT = []
FAIL = []


def emit(name, ok, detail):
    OUT.append(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    if not ok:
        FAIL.append(name)


rng = np.random.default_rng(20261125)

# ---------------------------------------------------------------- A  Thm DQ1 weights
worst = dict(sum=0.0, chorus=0.0, kkt=0.0, uniq=np.inf, mono=0)
for trial in range(2000):
    K = int(rng.integers(2, 8))
    pi = rng.dirichlet(np.ones(K)); t2 = float(rng.exponential()); v = rng.exponential(size=K)
    w = dq_weights(pi, t2, v)
    worst["sum"] = max(worst["sum"], abs(w.sum() - 1))
    lam = t2 / (t2 + v); W = (1 / (v + t2)).sum(); Lam = 1 - (pi * lam).sum()
    om = pi * lam + Lam * (1 / (v + t2)) / W                        # 03 Thm 3.1 with J = all clients
    worst["chorus"] = max(worst["chorus"], np.abs(w - om).max())
    kkt = (t2 + v) * w - t2 * pi                                    # Chorus.kkt: constant across k
    worst["kkt"] = max(worst["kkt"], kkt.max() - kkt.min())
    E = lambda a: t2 * ((a - pi) ** 2).sum() + (a ** 2 * v).sum()   # risk, J = all
    d = rng.normal(size=K); d -= d.mean()                           # any other a with sum 1
    a = w + 0.1 * d / np.linalg.norm(d)                            # exact quadratic identity: any size
    gap = E(a) - E(w); pred = ((a - w) ** 2 * (t2 + v)).sum()       # dq_excess
    worst["uniq"] = min(worst["uniq"], gap / pred)
    k = int(rng.integers(K)); x, y = sorted(rng.exponential(size=2))
    vx, vy = v.copy(), v.copy(); vx[k], vy[k] = x, y
    if dq_weights(pi, t2, vy)[k] > dq_weights(pi, t2, vx)[k] + 1e-12:
        worst["mono"] += 1
emit("A1 dq_weights sums to 1", worst["sum"] < 1e-12, f"max |sum-1| {worst['sum']:.1e} (2000 random instances)")
emit("A2 dq_weights = CHORUS omega (J = all)", worst["chorus"] < 1e-12, f"max |w - omega| {worst['chorus']:.1e}")
emit("A3 KKT constant (t2+v)w - t2 pi", worst["kkt"] < 1e-12, f"max spread {worst['kkt']:.1e}")
emit("A4 dq_excess / dq_unique", abs(worst["uniq"] - 1) < 1e-9,
     f"E(a)-E(w*) / sum (a-w*)^2 (t2+v) = {worst['uniq']:.9f} (min over trials; =1 means exact, so w* unique)")
emit("A5 dq_mono_own (w*_k antitone in own v_k)", worst["mono"] == 0, f"violations {worst['mono']}/2000")

# ---------------------------------------------------------------- B  pooled tau2 estimator
K, d, S = 5, 1, 200000
pi = np.array([.4, .25, .15, .12, .08]); t2, V = 0.7, np.array([.2, .5, .1, .9, .3])
seen = np.ones((S, K, d), bool)
dh = rng.normal(size=(S, 1, d)) * 3 + rng.normal(size=(S, K, d)) * np.sqrt(t2 + V)[None, :, None]   # common mean
Vb = np.broadcast_to(V[None, :, None], (S, K, d))
pk = pi; Q = (pk[None, :, None] * (dh - (pk[None, :, None] * dh).sum(1, keepdims=True)) ** 2).sum(1)
untr = (Q - (pk * (1 - pk) * V).sum()) / (1 - (pk ** 2).sum())          # the estimator before max(0, .)
se = untr.std() / np.sqrt(S)
emit("B1 tau2 estimator unbiased before truncation", abs(untr.mean() - t2) < 4 * se,
     f"mean {untr.mean():.4f} vs tau2 {t2} (se {se:.4f})")
tr = pooled_tau2_exact(dh, Vb, seen, pi, np.zeros(d, int)).ravel()
emit("B2 truncated (code) estimator biased up", tr.mean() > t2, f"code mean {tr.mean():.4f} > {t2}: 'exact' claims hold "
     "only before truncation (09 erratum wording)")
q = 0.3
dhq = rng.normal(size=(S, 1, d)) + rng.normal(size=(S, K, d)) * np.sqrt(t2 + q + V)[None, :, None]
Qq = (pk[None, :, None] * (dhq - (pk[None, :, None] * dhq).sum(1, keepdims=True)) ** 2).sum(1)
untrq = (Qq - (pk * (1 - pk) * (V + q)).sum()) / (1 - (pk ** 2).sum())   # q common to all clients, P = V + q used
untr_noq = (Qq - (pk * (1 - pk) * V).sum()) / (1 - (pk ** 2).sum())     # V without the drift
emit("B3 tau_bias_eq_q (using V instead of P = V+q shifts the estimate by exactly q)",
     abs((untr_noq - untrq).mean() - q) < 1e-12, f"shift {(untr_noq - untrq).mean():.12f} vs q {q}")
one = np.zeros((1, K, d), bool); one[0, 2, 0] = True
emit("B4 one reporter -> estimator 0 (1 - sum p^2 = 0)", pooled_tau2_exact(dh[:1], Vb[:1], one, pi, np.zeros(d, int)).item() == 0.0,
     "lone reporter gives no information (one_sub_sq_eq_zero_iff)")

# ---------------------------------------------------------------- C  Prop W weights (bsim.py:199-206, copied)
bad = 0
for trial in range(2000):
    K = int(rng.integers(2, 8)); prn = rng.dirichlet(np.ones(K)); rho2 = float(rng.exponential())
    qk = rng.exponential(size=K)
    den = 1.0 / (rho2 + qk)
    half_nu = (1 - (prn * rho2 * den).sum()) / den.sum()
    w = (prn * rho2 + half_nu) * den
    obj = lambda a: ((a - prn) ** 2 * rho2 + a ** 2 * qk).sum()    # O6(b) objective with m_k = rho2, v_k = q_k
    dd = rng.normal(size=K); dd -= dd.mean(); a = w + 0.1 * dd / np.linalg.norm(dd)
    if abs(w.sum() - 1) > 1e-12 or abs((obj(a) - obj(w)) / ((rho2 + qk) * (a - w) ** 2).sum() - 1) > 1e-9:
        bad += 1
emit("C1 Prop W code weights = unique minimiser (propW_obj_sub)", bad == 0, f"violations {bad}/2000")

# ---------------------------------------------------------------- D  Kalman memory steady state (code recursion)
s2 = 1.0; p = np.full(5, 0.2); Robs = s2 * (1 - 2 * p[0] + (p ** 2).sum())  # dfc_smallnet.py:323


def ss_gain(q, R, iters=500):
    P = 1e6
    for _ in range(iters):
        gain = P / max(P + R, 1e-300); P = (1 - gain) * P + q   # dfc_smallnet.py:333-334, then prediction + q
    return gain


OUT.append(f"    D: R = s2(1-2p+sum p^2) = {Robs:.3f} s2 for 5 equal reporters; gain at q = 0.5 s2 with R = s2 would be "
           f"{ss_gain(0.5, 1.0):.6f}")
Kstar = (np.sqrt(185) - 5) / 16
gain = ss_gain(0.5 * s2, Robs)
emit("D1 code Kalman gain at q = 0.5 s2, 5 equal reporters", abs(gain - Kstar) < 1e-10,
     f"{gain:.6f} = (sqrt185-5)/16 = {Kstar:.6f} (NOT 0.5: '-k0.5' is not '-g0.5' unless R = s2)")

# ---------------------------------------------------------------- E  -rr sampler: WOR vs WR report noise
def report_noise(x, a, n, B, wor, reps=40000, seed=0):
    """Var of sum_j c_j xbar_j for a centred population of size n (unit variance), c_j = (1-x)^(a-1-j)/a,
    minibatches drawn as the code does: -rr = dfc_smallnet.rr_sampler (continuing permutation pointer)."""
    r = np.random.default_rng(seed)
    pop = r.normal(size=n); pop = (pop - pop.mean()) / pop.std()
    c = (1 - x) ** (a - 1 - np.arange(a)) / a
    perm, ptr, out = None, 0, np.empty(reps)
    for i in range(reps):
        tot = 0.0
        for j in range(a):
            if wor:
                idx = []
                while len(idx) < B:                                     # copy of rr_sampler's loop
                    if perm is None or ptr >= n:
                        perm = r.permutation(n); ptr = 0
                    take = min(B - len(idx), n - ptr)
                    idx.extend(perm[ptr:ptr + take]); ptr += take
                idx = np.array(idx)
            else:
                idx = r.integers(0, n, B)
            tot += c[j] * pop[idx].mean()
        out[i] = tot
    formula_wr = (c ** 2).sum() / B
    formula_wor = 1 / (n - 1) * ((n / B) * (c ** 2).sum() - c.sum() ** 2)
    return out.var(), formula_wr, formula_wor


for x, a, n, B in ((0.5, 4, 32, 4), (1.0, 4, 32, 4), (1.5, 2, 6, 1), (1.5, 4, 32, 4)):
    vw, fw, fo = report_noise(x, a, n, B, True, seed=1)
    vr, _, _ = report_noise(x, a, n, B, False, seed=2)
    OUT.append(f"    E: x={x} a={a} n={n} B={B}: WOR sim {vw:.5f} (fresh-perm formula {fo:.5f}) | WR sim {vr:.5f} "
               f"(formula {fw:.5f}) | WOR/WR {vw / vr:.3f}")
    if x <= 1:
        emit(f"E1 -rr reduces noise at x={x} (cpath_dq2)", vw < vr, f"WOR {vw:.5f} < WR {vr:.5f}")
    elif (a, n, B) == (2, 6, 1):
        emit("E2 -rr can increase noise at x=1.5 (dq2_counterexample, a=2 n=6 B=1)", vw > vr,
             f"WOR {vw:.5f} > WR {vr:.5f}; Lean exact 29/80={29/80:.5f} vs 5/16={5/16:.5f} for a fresh permutation")

# ---------------------------------------------------------------- F  n_eff cap at GPT-2's measured lr*h
def neff(a, x):
    u = 1 - x
    return sum(u ** i for i in range(a)) ** 2 / sum(u ** (2 * i) for i in range(a))


for x in (1.412, 0.857, 0.577):                                     # clients 2/1 (start r0) and 2 (mid r0)
    if 1 < x < 2:
        res = {a: neff(a, x) > (2 - x) / x for a in range(1, 11)}
        ok = all(res[a] == (a % 2 == 1) for a in res)
        emit(f"F1 GPT-2 lr*h={x}: cap fails iff a odd", ok,
             "fails at a = " + ",".join(str(a) for a in res if res[a]) + f"; cap (2-x)/x = {(2 - x) / x:.3f}")
    else:
        emit(f"F2 GPT-2 lr*h={x} <= 1: cap holds for every a", all(neff(a, x) <= (2 - x) / x + 1e-12 for a in range(1, 41)),
             f"cap {(2 - x) / x:.3f}")

OUT.append(f"\n{len(FAIL)} failures" + (": " + ", ".join(FAIL) if FAIL else ""))
txt = "\n".join(OUT)
print(txt)
with open(os.path.join(ROOT, "code", "results", "check_review_2026_11_25.txt"), "w") as f:
    f.write(txt + "\n")
sys.exit(1 if FAIL else 0)
