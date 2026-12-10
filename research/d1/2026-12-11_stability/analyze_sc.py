"""Summarise sc_smallnet.py rows: per (world, lrx, arm, gamma, c0): blow-ups, median F (plain / PP2), osc, fires,
and paired differences vs SAFE2 on the same seed (negative = better). usage: python analyze_sc.py ROWS.jsonl"""
import sys
import json
from collections import defaultdict
import numpy as np

rows = [json.loads(x) for x in open(sys.argv[1])]
ref = {(r["world"], r["lrx"], r["seed"]): r for r in rows if r["arm"] == "SAFE2"}
grp = defaultdict(list)
for r in rows:
    key = (r["world"], r["lrx"], r["arm"]) + ((r["gamma"], r["c0"]) if r["arm"].startswith("SAFE2SC") else ("-", "-"))
    grp[key].append(r)


def F(r, d):
    return np.inf if r[f"F_{d}"] is None else r[f"F_{d}"]


print("world lrx arm gamma c0 | n blowP blowPP2 | medF_plain medF_PP2 q90F_plain | med_osc fires | "
      "dPlain mean/med/wins | dPP2 mean/med/wins  (vs SAFE2, same seed)")
for key in sorted(grp, key=lambda k: (k[0], k[1], k[2], str(k[3]), str(k[4]))):
    R = grp[key]
    fp = np.array([F(r, "plain") for r in R]); fq = np.array([F(r, "PP2") for r in R])
    osc = [r["osc"] for r in R if r["osc"] is not None]
    line = (f"{key[0]:4s} {key[1]:.1f} {key[2]:8s} {key[3]!s:4s} {key[4]!s:4s} | {len(R):3d} "
            f"{sum(r['blow_plain'] for r in R):3d} {sum(r['blow_PP2'] for r in R):3d} | "
            f"{np.median(fp):.4f} {np.median(fq):.4f} {np.quantile(fp, .9):.4f} | "
            f"{(np.median(osc) if osc else np.nan):.4f} {np.mean([r['fires'] for r in R]):5.1f}")
    if key[2] != "SAFE2":
        out = []
        for d in ("plain", "PP2"):
            dd = np.array([F(r, d) - F(ref[(r["world"], r["lrx"], r["seed"])], d) for r in R
                           if (r["world"], r["lrx"], r["seed"]) in ref])
            dd = dd[np.isfinite(dd)]
            out.append(f"{dd.mean():+.4f}/{np.median(dd):+.4f}/{(dd < 0).sum()}of{len(dd)}" if len(dd) else "na")
        line += " | " + " | ".join(out)
    print(line)
