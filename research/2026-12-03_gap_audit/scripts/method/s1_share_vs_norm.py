"""S1: is the LM10/SPEC-6.1 per-round share essentially a norm^2 share? (Compose demo recordings, X seed 100, T=12)
Also: dashboard 'pull' (over reported rounds) vs analyze_lm10.rho (non-reporting rounds count s=0)."""
import json, sys, numpy as np
REC = r"D:/iitb/code/fl/dashboard/recordings/"
LR0, DEC = 0.2, 20.0
for f in ["X_COVER-clip_s100", "X_FedAvg-n_s100"]:
    ev = [json.loads(l) for l in open(REC + f + ".jsonl")]
    rounds = [e for e in ev if e["type"] == "round"]
    naive = "FedAvg" in f
    pred, obs = [], []
    S = np.zeros(5); F = 0.0; nv = 0
    Sr = np.zeros(5); Fr = np.zeros(5); nr = np.zeros(5)
    for e in rounds:
        cl = e["clients"]; rep = [c for c in cl if c.get("influence")]
        n = len(rep)
        if n == 0: continue
        lr = e["lr"]
        mag = []
        for c in rep:
            inf = c["influence"]; y = c["report_norm"]
            if naive: y = y * lr * c["steps"]          # raw delta norm = lr*steps*|rep|
            mag.append((inf["weight"] * inf["clip"] * y) ** 2)
        mag = np.array(mag); p = mag / mag.sum()
        for c, pk in zip(rep, p):
            pred.append(pk); obs.append(c["influence"]["share"])
        nv += 1; F += 1.0 / n
        for c in rep:
            k = c["cid"]; s = c["influence"]["share"]
            S[k] += s; Sr[k] += s; Fr[k] += 1.0 / n; nr[k] += 1
    pred, obs = np.array(pred), np.array(obs)
    print(f, "| rounds", nv)
    print("  share vs norm^2-share: corr %.3f, mean |diff| %.3f, max |diff| %.3f" % (np.corrcoef(pred, obs)[0, 1], np.abs(pred - obs).mean(), np.abs(pred - obs).max()))
    rho_lm10 = (S / nv) / (F / nv)
    pull_dash = np.where(nr > 0, Sr / np.maximum(Fr, 1e-12), np.nan)
    print("  rho_k analyze_lm10 (absent rounds s=0):", np.round(rho_lm10, 3))
    print("  pull_k dashboard (reported rounds only):", np.round(pull_dash, 3), " rounds reported", nr.astype(int))
    # outcome gains
    end = [e for e in ev if e["type"] == "run_end"][0]["summary"]
    g = np.array(end["base_pc"]) - np.array(end["pc"])
    print("  gains g_k:", np.round(g, 3), " G_k:", np.round(g / g.sum(), 3), " steps:", end["steps"])
# theory: one report capped at kappa*m among n-1 reports of norm m, all orthogonal
print("\nOrthogonal-report bound: pull of a clipped report = n k^2/(k^2+n-1)")
for kap in (1.0, 1.15, 1.25, 1.5, 2.0):
    print("  kappa %.2f:" % kap, " ".join("n=%d %.2f" % (n, n * kap**2 / (kap**2 + n - 1)) for n in (2, 3, 4, 5)))
# kappa needed for pull <= 1.25:  n k^2 = 1.25(k^2+n-1)  -> k^2 = 1.25(n-1)/(n-1.25)
for n in (3, 4, 5):
    print("  n=%d: kappa for pull 1.25 = %.3f" % (n, (1.25 * (n - 1) / (n - 1.25)) ** 0.5))
