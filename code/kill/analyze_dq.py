"""Paired analysis of the DQ dev sweep (02_math/10 §6). usage: python analyze_dq.py dev_dq.json
For every world, arm and deployment: mean xent, mean/worst acc, and paired differences (mean ± sd, seeds better)
against COVER plain, COVER+PP2, and EBDFC-k0.4 in the same deployment."""
import sys, json
import numpy as np

D = json.load(open(sys.argv[1]))
get = {(r["world"], r["arm"], r["deploy"], r["seed"]): r for r in D["runs"]}
worlds = list(dict.fromkeys(r["world"] for r in D["runs"]))
arms = list(dict.fromkeys(r["arm"] for r in D["runs"]))
seeds = sorted({r["seed"] for r in D["runs"]})


def diff(w, a, d, ra, rd, key="xent"):
    x = [get[(w, a, d, s)][key] - get[(w, ra, rd, s)][key] for s in seeds
         if key in get[(w, a, d, s)] and key in get[(w, ra, rd, s)]]
    if not x:
        return "   n/a          "
    better = sum((v < 0) if key == "xent" else (v > 0) for v in x)
    return f"{np.mean(x):+.4f}±{np.std(x):.4f} ({better}/{len(x)})"


for w in worlds:
    print(f"\n=== {w} ({len(seeds)} paired seeds); xent lower is better ===")
    print(f"{'arm':20s} {'dep':5s} {'xent':>7s} {'mean':>6s} {'worst':>6s} | {'vs COVER plain':>22s} | {'vs COVER+PP2':>22s}"
          f" | {'vs EBDFC-k0.4 same dep':>22s} | dworst vs COVER same dep")
    for a in arms:
        for d in ("plain", "PP2"):
            R = [get[(w, a, d, s)] for s in seeds if "xent" in get[(w, a, d, s)]]
            if not R:
                print(f"{a:20s} {d:5s} all diverged"); continue
            hp = D["best"].get(f"{w}|{a}|{d}")
            print(f"{a:20s} {d:5s} {np.mean([r['xent'] for r in R]):7.4f} {np.mean([r['mean'] for r in R]):6.3f} "
                  f"{np.mean([r['worst'] for r in R]):6.3f} | {diff(w, a, d, 'COVER', 'plain'):>22s} | "
                  f"{diff(w, a, d, 'COVER', 'PP2'):>22s} | "
                  f"{diff(w, a, d, 'EBDFC-k0.4', d) if 'EBDFC-k0.4' in arms else '':>22s} | "
                  f"{diff(w, a, d, 'COVER', d, 'worst')}  hp {hp}"
                  + (f"  [{len(seeds) - len(R)} diverged]" if len(R) < len(seeds) else ""))
