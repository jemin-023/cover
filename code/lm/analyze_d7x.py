"""analyze_d7x.py - UNREGISTERED exploratory analysis of the D7 extension (LM13x kernels). Label every number [exploratory].
COVER rows: results/lm/lm11/lm11_w*.jsonl, arm COVER-rtr2-r0-clip, lr0 0.2 (same reference as prereg_lm13_p2).
Baseline rows: results/lm/lm13x/lm13xf_*.jsonl (X, lr0 0.00632, re-tuned server step) and lm13xq*_*.jsonl (QX, lr0 0.02, P2-selected configs)
d = F(COVER) - F(baseline) per seed, F = xent, lower is better; d < 0 means COVER better. Wilcoxon one-sided, no multiplicity claim."""
import glob, json, os, sys, collections
import numpy as np
from scipy.stats import wilcoxon
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "lm")
COVER = "COVER-rtr2-r0-clip"
def rows(pat):
    out = []
    for f in sorted(glob.glob(pat)):
        for l in open(f):
            l = l.strip()
            if l: out.append(json.loads(l))
    return out
cov = {(r["world"], r["seed"], r["arm"]): r for r in rows(os.path.join(RES, "lm11", "lm11_w*.jsonl"))
       if r["arm"] in (COVER, COVER + "+PP2") and abs(r["lr0"] - 0.2) < 1e-9}
base = collections.defaultdict(dict)
for r in rows(os.path.join(RES, "lm13x", "k*", "lm13x[fq]*_w*.jsonl")):
    base[(r["world"], r["arm"], tuple(r["hp"]), r["lr0"])][r["seed"]] = r
print("D7 extension [exploratory, unregistered]. d = xent(COVER, LM11 rows) - xent(baseline); d < 0: COVER better.")
for (w, arm, hp, lr0), d in sorted(base.items()):
    ca = COVER + ("+PP2" if arm.endswith("+PP2") else "")
    seeds = sorted(s for s in d if (w, s, ca) in cov)
    x = np.array([cov[(w, s, ca)]["xent"] - d[s]["xent"] for s in seeds])
    if len(x) < 5: print(f"{w} {arm} hp={hp} lr0={lr0}: n={len(x)} (too few)"); continue
    p = wilcoxon(x, alternative="less").pvalue if np.any(x != 0) else 1.0
    se = x.std(ddof=1) / np.sqrt(len(x))
    print(f"{w} {arm:14s} hp={hp} lr0={lr0}: n={len(x)} mean d={x.mean():+.4f} (se {se:.4f}) COVER better on {int((x<0).sum())}/{len(x)}  one-sided Wilcoxon p={p:.2e}  baseline mean xent={np.mean([d[s]['xent'] for s in seeds]):.4f}")
