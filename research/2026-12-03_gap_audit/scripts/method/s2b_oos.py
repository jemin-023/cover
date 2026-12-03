"""S2b: out-of-sample version of S2 (X world, COVER-clip (1.0,0.5)): the predictor was proposed on LM7 seeds 130-149
(WORKLOG 2026-11-27), so test only on seeds outside 130-149, one verdict per seed (bad if ANY row of that seed is bad)."""
import json, glob, os, sys, numpy as np
from scipy.stats import fisher_exact
sys.path.insert(0, "."); from sched import schedule
RES = "D:/iitb/code/results/lm/"
def d1(r):
    if r.get("ok") is False or "hist" not in r: return True
    b = np.mean(r["base_pc"]); return any(np.mean(c) > b for _, c in r["hist"])
bys = {}
for f in glob.glob(RES + "*.jsonl"):
    for line in open(f):
        try: r = json.loads(line)
        except Exception: continue
        if isinstance(r, dict) and r.get("arm") == "COVER-clip" and r.get("hp") == [1.0, 0.5] and r.get("T") == 40 \
           and r.get("world") == "X" and r.get("deploy", "plain") == "plain":
            bys.setdefault(r["seed"], []).append(r)
xs = [r["xent"] for v in bys.values() for r in v if np.isfinite(r.get("xent", np.inf))]
med = np.median(xs)
def flag(seed):
    st, _ = schedule(seed, 40, "X", "COVER")
    for t in range(10):
        R = np.nonzero(st[t])[0]; w = sum(k >= 3 for k in R)
        if w >= 1 and 2 * w >= len(R): return True
    return False
for nm, sel in (("out-of-sample (not 130-149)", lambda s: not 130 <= s <= 149), ("LM7 seeds 130-149 (in-sample)", lambda s: 130 <= s <= 149)):
    tab = np.array([[flag(s), any(d1(r) or r["xent"] > med + 0.1 for r in v), any(d1(r) for r in v)] for s, v in bys.items() if sel(s)])
    for j, lab in ((1, "bad (D1 or F>median+0.1)"), (2, "D1 only")):
        a = tab[tab[:, 0], j]; b = tab[~tab[:, 0], j]
        p = fisher_exact([[a.sum(), len(a) - a.sum()], [b.sum(), len(b) - b.sum()]], alternative="greater")[1]
        print(f"{nm}: {lab}: flagged {a.sum()}/{len(a)}, unflagged {b.sum()}/{len(b)}, Fisher one-sided p {p:.2g}")
print("median F", round(med, 4), "seeds", len(bys))
