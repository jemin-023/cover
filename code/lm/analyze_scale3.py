"""analyze_scale3.py - applies code/results/lm/prereg_scale3.md as written (primary T-A, T-B on PP2 with Holm, T-C stability).
Written with the prereg, before any SCALE3 row existed.
usage: python code/lm/analyze_scale3.py [results_dir]      (default code/results/lm/scale3: scale3X_w*.jsonl)
       python code/lm/analyze_scale3.py --power            (exact one-sided Wilcoxon p at n = 10 for 10/10 and 9/10 wins)
Writes <results_dir>/../scale3_analysis.txt."""
import glob
import json
import os
import sys

import numpy as np
from scipy.stats import wilcoxon

if "--power" in sys.argv:
    d10 = np.arange(1, 11) * -1.0
    d9 = d10.copy(); d9[0] = 1.0                                   # one loss at the smallest |d| rank
    print("n=10, 10/10 wins: p =", wilcoxon(d10, alternative="less").pvalue)
    print("n=10, 9/10 wins (loss at rank 1): p =", wilcoxon(d9, alternative="less").pvalue)
    sys.exit(0)

HERE = os.path.dirname(os.path.abspath(__file__))
RES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "results", "lm", "scale3")
SEEDS = list(range(271, 281))
COVER, NOVA, NAIVE = "COVER-rtr2-r0-clip", "FedNova-clip", "FedAvg-n"
MIN_PAIRS = 8
rows = {}
for f in sorted(glob.glob(os.path.join(RES, "scale3X_w*.jsonl"))):
    for line in open(f):
        r = json.loads(line)
        if r["seed"] in SEEDS:
            rows[(r["arm"], r["seed"])] = r                         # plain rows: bare arm name; PP2 rows: "arm+PP2"


def F(r):
    x = float(r["xent"])
    return x if np.isfinite(x) else 10.0


base = lambda r: float(np.mean(r["base_pc"]))
out = []


def p(s=""):
    print(s)
    out.append(s)


def wil(d):
    d = np.asarray(d, float)
    pv = wilcoxon(d, alternative="less").pvalue if len(d) and np.any(d != 0) else 1.0
    return pv


def line(name, d, pv):
    d = np.asarray(d, float)
    return (f"{name}: n={len(d)} mean {d.mean():+.4f} median {np.median(d):+.4f} wins {(d < 0).sum()}/{len(d)} "
            f"p(one-sided exact Wilcoxon, <0) {pv:.3g}")


p("SCALE3 analysis (prereg_scale3.md); TinyLlama-1.1B, world X, T=30, seeds 271-280; F = xent, lower is better")
for dep, sfx in (("PP2", "+PP2"), ("plain", "")):
    for a in (COVER, NOVA, NAIVE):
        v = [(s, rows[(a + sfx, s)]) for s in SEEDS if (a + sfx, s) in rows]
        p(f"  {dep:5s} {a:20s} n={len(v)}  F " + " ".join(f"{F(r):.3f}" for _, r in v)
          + (f"  | mean {np.mean([F(r) for _, r in v]):.4f}" if v else ""))
missing = [(a, s) for a in (COVER, NOVA, NAIVE) for s in SEEDS if (a, s) not in rows or (a + "+PP2", s) not in rows]
p(f"  missing (arm, seed): {missing}")

p("\n== primary (PP2 deploy; Holm over T-A, T-B; alpha .05; pairs < 8 -> FAIL)")
res = {}
for name, other in (("T-A", NAIVE), ("T-B", NOVA)):
    S = [s for s in SEEDS if (COVER + "+PP2", s) in rows and (other + "+PP2", s) in rows]
    d = [F(rows[(COVER + "+PP2", s)]) - F(rows[(other + "+PP2", s)]) for s in S]
    res[name] = (d, wil(d))
    p("  " + line(f"{name} d = F_PP2(COVER) - F_PP2({other})", d, res[name][1]))
order = sorted(res, key=lambda k: res[k][1])
holm, prev = {}, 0.0
for i, k in enumerate(order):
    prev = max(prev, min(1.0, res[k][1] * (len(order) - i)))
    holm[k] = prev
verd = {}
for k in ("T-A", "T-B"):
    d = res[k][0]
    verd[k] = "PASS" if len(d) >= MIN_PAIRS and holm[k] < 0.05 else "FAIL"
    p(f"  {k}: Holm-adjusted p {holm[k]:.4g} (n={len(d)}) -> {verd[k]}")
bad = []
for s in SEEDS:
    r = rows.get((COVER, s))
    if r is None:
        bad.append((s, "missing"))
    elif not np.isfinite(float(r["xent"])) or not float(r["xent"]) < base(r):
        bad.append((s, f"F {float(r['xent']):.3f} vs base {base(r):.3f}"))
n_cover = sum((COVER, s) in rows for s in SEEDS)
verd["T-C"] = "PASS" if n_cover >= MIN_PAIRS and not [b for b in bad if b[1] != "missing"] else "FAIL"
p(f"  T-C (every {COVER} run finite, plain F below base; n={n_cover}): {verd['T-C']}  violations {bad}")

p("\n== secondary (no claim on failure)")
for name, other in (("plain S-A", NAIVE), ("plain S-B", NOVA)):
    S = [s for s in SEEDS if (COVER, s) in rows and (other, s) in rows]
    d = [F(rows[(COVER, s)]) - F(rows[(other, s)]) for s in S]
    p("  " + line(f"{name} d = F_plain(COVER) - F_plain({other})", d, wil(d)))
for a in (COVER, NOVA, NAIVE):
    v = [rows[(a, s)] for s in SEEDS if (a, s) in rows]
    if not v:
        continue
    d1 = [r["seed"] for r in v if any(float(np.mean(c)) > base(r) for _, c in r["hist"]) or not np.isfinite(float(r["xent"]))]
    div = [r["seed"] for r in v if not np.isfinite(float(r["xent"])) or float(r["xent"]) >= base(r)]
    w = np.mean([float(r["worst"]) for r in v])
    below = np.mean([int(np.sum(np.array(r["pc"]) < np.array(r["base_pc"]))) for r in v])
    p(f"  {a:20s} worst-client CE mean {w:.3f}; clients below base {below:.2f}/5; D1 seeds {d1}; final F >= base {div}")
p("\nVERDICT: " + ("ALL PRIMARY RULES PASS" if all(v == "PASS" for v in verd.values()) else "NOT ALL PRIMARY RULES PASS")
  + "  " + str(verd))
open(os.path.join(RES, "..", "scale3_analysis.txt"), "w").write("\n".join(out) + "\n")
