"""analyze_scale2.py - applies the rules of code/results/lm/prereg_scale2.md as written (primary S-A, S-B with Holm, S-C).
Reads code/results/lm/scale2/scale2X_ws*.jsonl. usage: .venv-lm/bin/python code/lm/analyze_scale2.py"""
import glob, json, os
import numpy as np
from scipy.stats import wilcoxon

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "lm", "scale2")
SEEDS = range(210, 216)
COVER, NOVA, NAIVE = "COVER-rtr2-r0-clip", "FedNova-clip", "FedAvg-n"
rows = {}
for f in sorted(glob.glob(os.path.join(RES, "scale2X_ws*.jsonl"))):
    for l in open(f):
        r = json.loads(l)
        if r["seed"] in SEEDS:
            rows[(r["arm"], r["seed"])] = r            # plain rows carry the bare arm name, PP2 rows "arm+PP2"
F = lambda r: float(r["xent"])
base = lambda r: float(np.mean(r["base_pc"]))
out = []
p = lambda s: (print(s), out.append(s))
p(f"SCALE2 analysis (prereg_scale2.md); TinyLlama-1.1B, world X, T=30, seeds 210-215; plain-deploy F_pi, lower is better")
for a in (COVER, NOVA, NAIVE):
    v = [rows[(a, s)] for s in SEEDS if (a, s) in rows]
    p(f"  {a:20s} n={len(v)}  F per seed " + " ".join(f"{F(r):.3f}" for r in v) + f"  | mean {np.mean([F(r) for r in v]):.4f}  base {np.mean([base(r) for r in v]):.4f}")
res = {}
for name, other in (("S-A", NAIVE), ("S-B", NOVA)):
    S = [s for s in SEEDS if (COVER, s) in rows and (other, s) in rows]
    d = np.array([F(rows[(COVER, s)]) - F(rows[(other, s)]) for s in S])
    pv = wilcoxon(d, alternative="less").pvalue if len(d) and np.any(d != 0) else 1.0
    res[name] = (d, pv)
    p(f"  {name} d = F({COVER}) - F({other}): n={len(d)} mean {d.mean():+.4f} median {np.median(d):+.4f} wins {(d < 0).sum()}/{len(d)} p(one-sided exact Wilcoxon) {pv:.4f}")
ps = sorted(res.items(), key=lambda kv: kv[1][1])
holm, prev = {}, 0.0
for i, (k, (d, pv)) in enumerate(ps):
    prev = max(prev, min(1.0, pv * (len(ps) - i))); holm[k] = prev
verd = {}
for k, (d, pv) in res.items():
    verd[k] = "PASS" if holm[k] < 0.05 and len(d) > 0 else "FAIL"
    p(f"  {k}: Holm-adjusted p {holm[k]:.4f} -> {verd[k]}")
bad = []
for s in SEEDS:
    r = rows.get((COVER, s))
    if r is None:
        bad.append((s, "missing")); continue
    if not np.isfinite(F(r)) or not F(r) < base(r):
        bad.append((s, f"F {F(r):.3f} vs base {base(r):.3f}"))
verd["S-C"] = "PASS" if not bad else "FAIL"
p(f"  S-C (every {COVER} run finite and below base F): {verd['S-C']}  violations {bad}")
p("secondary (no claim on failure):")
for a in (COVER, NOVA, NAIVE):
    v = [rows[(a, s)] for s in SEEDS if (a, s) in rows]
    w = np.mean([float(r["worst"]) for r in v])
    below = np.mean([int(np.sum(np.array(r["pc"]) < np.array(r["base_pc"]))) for r in v])
    pp = [rows[(a + "+PP2", s)] for s in SEEDS if (a + "+PP2", s) in rows]
    p(f"  {a:20s} worst-client CE mean {w:.3f}; clients below base {below:.2f}/5; PP2 deploy F mean {np.mean([F(r) for r in pp]):.4f} (n={len(pp)})")
p("VERDICT: " + ("ALL PRIMARY RULES PASS" if all(v == "PASS" for v in verd.values()) else "NOT ALL PRIMARY RULES PASS") + "  " + str(verd))
open(os.path.join(RES, "..", "scale2_analysis.txt"), "w").write("\n".join(out) + "\n")
