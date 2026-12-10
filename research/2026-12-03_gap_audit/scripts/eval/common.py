import json, glob, os, numpy as np
RES = r"D:/iitb/code/results/lm"
def load(pattern):
    rows = []
    for f in sorted(glob.glob(os.path.join(RES, pattern))):
        for line in open(f):
            line = line.strip()
            if not line: continue
            r = json.loads(line); r["_file"] = os.path.basename(f); rows.append(r)
    return rows
from scipy import stats
FAIL = 10.0
def F(r, key="xent"):
    v = r.get(key)
    if r.get("ok") is False or v is None or (isinstance(v, float) and not np.isfinite(v)):
        return FAIL if key in ("xent","mixt","worst","weak") else np.nan
    return v
def index(rows):
    d = {}
    for r in rows:
        d.setdefault((r["world"], r["arm"], r["seed"]), r)
    return d
def hl(d):
    d = np.asarray(d); w = [(d[i]+d[j])/2 for i in range(len(d)) for j in range(i, len(d))]
    return float(np.median(w))
def wil(d, alt="less"):
    d = np.asarray(d)
    if not np.any(d != 0): return 1.0
    try: return float(stats.wilcoxon(d, alternative=alt, method="exact" if len(d) <= 25 and len(np.unique(np.abs(d[d!=0])))==len(d[d!=0]) else "auto").pvalue)
    except Exception: return float(stats.wilcoxon(d, alternative=alt).pvalue)
def boot(d, n=20000, seed=1):
    d = np.asarray(d); rng = np.random.default_rng(seed)
    b = d[rng.integers(0, len(d), (n, len(d)))].mean(1)
    return np.percentile(b, 2.5), np.percentile(b, 97.5)
def tci(d):
    d = np.asarray(d); hw = stats.t.ppf(.975, len(d)-1)*d.std(ddof=1)/len(d)**.5
    return d.mean()-hw, d.mean()+hw
def desc(d):
    d = np.asarray(d, float)
    if len(d) == 0: return "n=0"
    lo, hi = boot(d) if len(d) > 2 else (np.nan, np.nan)
    return (f"n={len(d):2d} mean {d.mean():+.4f} median {np.median(d):+.4f} HL {hl(d):+.4f} wins {int((d<0).sum())}/{len(d)} "
            f"p<{wil(d,'less'):.2e} p>{wil(d,'greater'):.2e} boot[{lo:+.4f},{hi:+.4f}]")
def strict_blow(r):
    if r.get("ok") is False or not np.isfinite(r.get("xent", np.inf)): return True
    return any(np.mean(c) > np.mean(r["base_pc"]) for _, c in r["hist"])
