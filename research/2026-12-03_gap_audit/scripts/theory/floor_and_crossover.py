"""(1) Thm 7.1(a) sanity + instance-wise reading; sign-flip core. (2) Prop 7.3 R* on GPT-2 tau_start numbers.
(3) Prop 7.5 R_HB range implied by the measured GPT-2 curvatures (quadratic proxy; stability check)."""
import json, numpy as np
rng = np.random.default_rng(7)
# ---- (1) K=5, weak clients 3,4 Out of a lower block, pi uniform, D=50, skewed (non-Gaussian) offsets
K, D, M = 5, 50, 200000
pi = np.full(K, .2); out = [3, 4]; cov = [0, 1, 2]
mu = rng.standard_normal(D)
beta = (rng.exponential(1.0, (M, K, D)) - 1.0)            # mean 0, var 1 per coord, skewed
g = mu + beta
target = (pi[:, None]*g).sum(1)
floor = D*1.0*sum(pi[k]**2 for k in out)
est_fednova = g[:, cov].mean(1)                            # renormalised covered mean (FedNova block estimate)
est_best = (pi[cov, None]*g[:, cov]).sum(1) + pi[out].sum()*mu  # oracle knowing mu (attains offset part)
for name, e in (("FedNova renorm", est_fednova), ("oracle-mu", est_best)):
    err = ((e - target)**2).sum(1)
    print(f"[1] {name:15s}: mean err {err.mean():.3f}  offset floor {floor:.3f}  instances below floor: {np.mean(err < floor):.3f}")
# sign-flip core: for a fixed rule output, worlds S and -S are indistinguishable; max of the two errors >= |S|^2
S = (pi[out, None]*beta[:2000, out]).sum(1); a = est_fednova[:2000] - (pi[cov, None]*g[:2000, cov]).sum(1) - pi[out].sum()*mu
e_plus = ((a - S)**2).sum(1); e_minus = ((a + S)**2).sum(1)
print(f"[1] sign-flip: min over draws of max(err(S),err(-S)) - |S|^2 = {np.min(np.maximum(e_plus, e_minus) - (S**2).sum(1)):.3e} (>=0);"
      f" mean of (e+ + e-)/2 - |a|^2 - |S|^2 = {np.max(np.abs((e_plus+e_minus)/2 - (a**2).sum(1) - (S**2).sum(1))):.1e}")
# ---- (2) R* from tau_start.jsonl (per-coordinate tau^2 and per-minibatch noise v, per block; 10 lower / 2 top blocks)
c = 0.7035
print("\n[2] Prop 7.3 R* = [D_low v_low + (1-c) D_top v_top] / (c s D_low tau_low^2), c = %.4f (D_b equal per layer)" % c)
rows = [json.loads(l) for l in open(r"D:/iitb/code/results/lm/tau_start.jsonl")]
for w in ("X", "H", "S1"):
    Rs = {2: [], 4: []}
    for r in (r for r in rows if r["world"] == w):
        t = np.array(r["tau2"]); v = np.array(r["noise"])
        num = v[:10].sum() + (1-c)*v[10:].sum(); tl = t[:10].sum()
        for s in (2, 4):
            Rs[s].append(num/(c*s*tl) if tl > 0 else np.inf)
    f = lambda a: f"median {np.median(a):.3g} range [{np.min(a):.3g}, {np.max(a):.3g}]"
    print(f"   {w:2s}: s=4 (legal) {f(Rs[4])};  s=2 (code) {f(Rs[2])}")
print("   (S1: tau_low^2 estimates straddle 0, so R* is infinite or huge: coverage cannot win in the proxy)")
# ---- (3) R_HB = (1-b)(2(1+b)-ah)/(ah(1+b)), a = eta_s * lr * tau_eff * phibar  (server-effective curvature)
tau_eff = 15.2
recs = [json.loads(l) for l in open(r"D:/iitb/code/results/lm/curvature_X_seed100.jsonl")]
hs = sorted({round(r["h_g"], 3) for r in recs} | {round(r["h_sec_r0"], 3) for r in recs})
print("\n[3] R_HB range over measured curvatures h in {h_g, h_sec}: %s" % hs)
for arm, (es, b) in (("FedNova-clip tuned X", (0.3, .5)), ("COVER-clip tuned X", (1.0, .5))):
    for lr in (0.2, 0.2/3):
        for phib in (1.0, 0.15):
            vals = []
            for h in hs:
                ah = es*lr*tau_eff*phib*h
                vals.append((1-b)*(2*(1+b)-ah)/(ah*(1+b)) if 0 < ah < 2*(1+b) else np.nan)
            vals = np.array(vals)
            print(f"   {arm:22s} lr={lr:.3f} phibar={phib}: R_HB min {np.nanmin(vals):.2g} max {np.nanmax(vals):.3g}; unstable directions {np.isnan(vals).sum()}/{len(vals)}")
