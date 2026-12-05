"""D7: how much of COVER's gap to naive FedAvg could tuning plausibly close? CPU bound from existing rows.
FedAvg-n in LM9/LM10 ran at hp (eta_s, beta) = (1.0, 0.0) and lr0 0.2 (COVER's local lr): never tuned.
Oracle early stopping: for each seed take the arm's BEST mean-CE over its eval marks (rounds 10, 20, 25, 30, 35, 40),
chosen with test data. The marks are coarse (first mark = round 10): where the minimum sits at the first mark, the true
early-stopped baseline may be lower still, so this is NOT an upper bound on what early stopping recovers. Paired by seed.
Same for FedNova-clip.
Run: py -3 -I b6_oracle_baselines.py <repo root>"""
import json, glob, os, sys
import numpy as np
from scipy.stats import wilcoxon
root = sys.argv[1]
R = {}
for p in ["research/d1/lm9_res/lm9_w*.jsonl", "code/results/lm/lm10_w*.jsonl"]:
    for f in glob.glob(os.path.join(root, p)):
        for l in open(f):
            r = json.loads(l)
            if r.get("exclude") is None and "hist" in r:
                R[(r["world"], r["arm"], r["seed"])] = r
def final(r): return r["xent"] if np.isfinite(r["xent"]) else 10.0
def best(r): return min(float(np.mean(pc)) for _, pc in r["hist"])
def best_round(r): return min(r["hist"], key=lambda h: np.mean(h[1]))[0] + 1
def hl(d):
    w = np.add.outer(d, d)[np.triu_indices(len(d))] / 2
    return float(np.median(w))
for w in ["X", "L", "QX", "H", "Q", "S1"]:
    print(f"== {w}")
    for ref in ["FedAvg-n", "FedNova-clip"]:
        seeds = sorted(s for (ww, a, s) in R if ww == w and a == ref and (w, "COVER-rtr2-r0-clip", s) in R)
        c = np.array([final(R[(w, "COVER-rtr2-r0-clip", s)]) for s in seeds])
        bf = np.array([final(R[(w, ref, s)]) for s in seeds]); bo = np.array([best(R[(w, ref, s)]) for s in seeds])
        br = [best_round(R[(w, ref, s)]) for s in seeds]
        d1, d2 = c - bf, c - bo
        p = wilcoxon(d2, alternative="less").pvalue if np.any(d2 != 0) else 1
        print(f"  {ref:13s} n={len(seeds)}  COVER final - {ref} final: HL {hl(d1):+.3f} wins {(d1 < 0).sum()}/{len(d1)} | "
              f"COVER final - {ref} ORACLE best mark: HL {hl(d2):+.3f} wins {(d2 < 0).sum()}/{len(d2)} p(one-sided) {p:.1e}; "
              f"{ref} best round median {int(np.median(br))} (range {min(br)}-{max(br)}); best at the first mark in {sum(b == 10 for b in br)}/{len(br)} seeds")
