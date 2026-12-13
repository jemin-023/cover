"""summ.py - descriptive summary of small-net rows (dev): per world, arm means, paired diffs vs FAN / FNC, probe R and G."""
import json
import sys
import numpy as np

rows = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
worlds = ["S1", "A1", "A2", "S2", "W5", "W8"]
for w in worlds:
    rw = [r for r in rows if r["world"] == w]
    if not rw:
        continue
    by = {}
    for r in rw:
        by.setdefault(r["arm"], {})[r["seed"]] = r
    pr = by.get("PROBE", {}) or by.get("NR", {})
    R = [r["R"] for r in pr.values()]
    G = [r["G"] for r in pr.values()]
    line = f"{w:3s} n_probe {len(R)} R {np.mean(R) if R else np.nan:.3f} [{min(R) if R else np.nan:.3f},{max(R) if R else np.nan:.3f}] G {np.mean(G) if G else np.nan:.3f}"
    print(line)
    for d in ("plain", "PP2"):
        for a in ("SAFE2", "FNC", "FAN", "NR"):
            if a not in by:
                continue
            for b in ("FAN", "FNC"):
                if b not in by or a == b:
                    continue
                ss = sorted(set(by[a]) & set(by[b]))
                x = [by[a][s][f"F_{d}"] - by[b][s][f"F_{d}"] for s in ss if by[a][s][f"F_{d}"] is not None and by[b][s][f"F_{d}"] is not None]
                if x:
                    print(f"   {d:5s} {a:5s}-{b:3s} n {len(x):2d} mean {np.mean(x):+.4f} sd {np.std(x, ddof=1) if len(x) > 1 else 0:.4f} wins {sum(v < 0 for v in x)}")
        for a in by:
            if a == "PROBE":
                continue
            v = [r[f"F_{d}"] for r in by[a].values() if r[f"F_{d}"] is not None]
            bl = sum(r[f"blow_{d}"] for r in by[a].values())
            print(f"   {d:5s} {a:5s} F mean {np.mean(v):.4f} n {len(v)} blow {bl}")
