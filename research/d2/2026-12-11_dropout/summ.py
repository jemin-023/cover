"""Summary of d2_smallnet rows (dev or confirmatory): per scenario x arm, paired against SAFE2 (same seed).
usage: python summ.py rows.jsonl [lrx]"""
import sys
import json
import numpy as np

rows = {}
for x in open(sys.argv[1]):
    r = json.loads(x)
    rows.setdefault((r["scen"], r["arm"], r["seed"], r["lrx"]), r)      # deterministic: drop duplicate lines
lrx = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
scens = sorted({k[0] for k in rows}, key="X CH DM S8 D0 RJ".split().index)
arms = sorted({k[1] for k in rows})
seeds = sorted({k[2] for k in rows})
F = lambda r, d: np.inf if r[f"F_{d}"] is None else r[f"F_{d}"]
for sc in scens:
    print(f"== {sc}")
    for a in arms:
        R = [rows.get((sc, a, s, lrx)) for s in seeds]
        B = [rows.get((sc, "SAFE2", s, lrx)) for s in seeds]
        R, B = zip(*[(r, b) for r, b in zip(R, B) if r and b])
        dp = np.array([F(r, "plain") - F(b, "plain") for r, b in zip(R, B)])
        dq = np.array([F(r, "PP2") - F(b, "PP2") for r, b in zip(R, B)])
        sp = [r["spike"] if r["spike"] is not None else np.inf for r in R]
        cm = [r["cmean"] for r in R if r["cmean"] is not None]
        fin = np.isfinite(dq)
        print(f"  {a:6s} n {len(R)} blow plain {sum(r['blow_plain'] for r in R):2d} PP2 {sum(r['blow_PP2'] for r in R):2d}"
              f" | F_PP2 med {np.median([F(r, 'PP2') for r in R]):.4f} | dPP2 mean {dq[fin].mean() if fin.any() else np.nan:+.4f}"
              f" med {np.median(dq):+.4f} wins {(dq < 0).sum()} | dplain med {np.median(dp):+.4f} wins {(dp < 0).sum()}"
              f" | spike med {np.median(sp):.3f} max {np.max(sp):.3f} | c {np.mean(cm):.3f}")
