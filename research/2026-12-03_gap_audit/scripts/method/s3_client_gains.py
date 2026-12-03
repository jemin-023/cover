"""S3: who pays for COVER? Paired per-seed client gains g_k = base_pc_k - pc_k (plain rows), D1 runs excluded,
and the n-weighted 'mixt' loss (data under-use). Existing rows only (used seeds, exploratory)."""
import json, glob, os, numpy as np
from scipy.stats import wilcoxon
RES = "D:/iitb/code/results/lm/"
def d1(r):
    if r.get("ok") is False or "hist" not in r: return True
    b = np.mean(r["base_pc"]); return any(np.mean(c) > b for _, c in r["hist"])
def load(files):
    out = {}
    for f in files:
        for line in open(RES + f):
            r = json.loads(line)
            if r.get("deploy", "plain") != "plain" or "+PP2" in r.get("arm", ""): continue
            out[(r["world"], r["arm"], r["seed"])] = r
    return out
def report(R, world, a, b, seeds):
    ps = [s for s in seeds if (world, a, s) in R and (world, b, s) in R and not d1(R[(world, a, s)]) and not d1(R[(world, b, s)])]
    if not ps: return
    ga = np.array([np.array(R[(world, a, s)]["base_pc"]) - R[(world, a, s)]["pc"] for s in ps])
    gb = np.array([np.array(R[(world, b, s)]["base_pc"]) - R[(world, b, s)]["pc"] for s in ps])
    d = ga - gb
    print(f"  {world}: {a} - {b}, n={len(ps)} seeds (D1 excluded)")
    print(f"     median g_k {a}: {np.round(np.median(ga, 0), 3)}   {b}: {np.round(np.median(gb, 0), 3)}")
    print(f"     paired d_k median {np.round(np.median(d, 0), 3)}  #seeds d_k<0 {(d < 0).sum(0)}")
    if len(ps) >= 6:
        print(f"     Wilcoxon two-sided p per client: {[round(wilcoxon(d[:, k]).pvalue, 4) for k in range(5)]}")
    print(f"     client-0 gain ratio {a}/{b} (medians) {np.median(ga[:, 0]) / np.median(gb[:, 0]):.2f}; "
          f"mixt (n-weighted CE) median {a} {np.median([R[(world, a, s)]['mixt'] for s in ps]):.4f} vs {b} {np.median([R[(world, b, s)]['mixt'] for s in ps]):.4f}; "
          f"xent {np.median([R[(world, a, s)]['xent'] for s in ps]):.4f} vs {np.median([R[(world, b, s)]['xent'] for s in ps]):.4f}")
print("LM8 (seeds 150-169, Kaggle T4 fp16): COVER-tr2-clip vs FedNova-clip")
R = load(["lm8_wk00.jsonl", "lm8_wk10.jsonl"])
for w in ("X", "H"):
    report(R, w, "COVER-tr2-clip", "FedNova-clip", range(150, 170))
    report(R, w, "COVER-clip", "FedNova-clip", range(150, 170))
print("\nlm9dev (used seeds, X 130/140/148/168, H 159): robust TR vs FedNova-clip and FedAvg-n")
R = load(["lm9dev_wk00.jsonl", "lm9dev_wk10.jsonl"])
for w, ss in (("X", (130, 140, 148, 168)), ("H", (159,))):
    report(R, w, "COVER-rtr2-r0-clip", "FedNova-clip", ss)
    report(R, w, "COVER-rtr2-r0-clip", "FedAvg-n", ss)
    report(R, w, "FedNova-clip", "FedAvg-n", ss)
print("\ndcp pilot (seeds 100-102): Q (client 0 holds 60%), X, H, L")
R = load([os.path.basename(f) for f in glob.glob(RES + "dcp_wk*.jsonl")] + ["dcpL_wL0.jsonl"])
for w in ("Q", "X", "H", "L"):
    report(R, w, "COVER-clip", "FedAvg-n", (100, 101, 102))
    report(R, w, "COVER-clip", "FedNova-clip", (100, 101, 102))
# G_0 conditioning
print("\nG_0 conditioning: runs with 0 < sum_k g_k < 0.2 (G_0 ill-conditioned) per (world, arm), all plain rows:")
cnt = {}
for f in glob.glob(RES + "*.jsonl"):
    for line in open(f):
        try: r = json.loads(line)
        except Exception: continue
        if not isinstance(r, dict) or "pc" not in r or "base_pc" not in r or "+PP2" in r.get("arm", ""): continue
        g = np.array(r["base_pc"]) - r["pc"]
        if not np.all(np.isfinite(g)): continue
        key = (r["world"], r["arm"]); c = cnt.setdefault(key, [0, 0, []])
        c[0] += 1
        if 0 < g.sum() < 0.2: c[1] += 1; c[2].append(round(float(g[0] / g.sum()), 2))
for k, (n, m, gs) in sorted(cnt.items()):
    if m: print(f"  {k}: {m}/{n} runs, their G_0 = {gs[:8]}")
