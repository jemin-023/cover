"""analyze.py -- tables for 13 from out/campaign.jsonl (eval seed 8310 at the 8300-tuned point). usage: analyze.py OUTDIR"""
import sys
import json
from collections import defaultdict

out = sys.argv[1]
R = [json.loads(l) for l in open(f"{out}/campaign.jsonl")]
by = {(r["block"], r["world"], r["arm"], r["eps"], r["s2mult"]): r for r in R}
W = ["X", "H", "S1"]
L = []
P = L.append


def f(r):
    return f"{r['F']:.5f}{'*' if r['edge'] else ' '}"


P("B. No DP: eval F (excess F_pi, seed 8310, tuned on 8300; * = edge of grid) and ratio to COVER / to DC")
for a in ("COVER", "DC", "SA-L", "SA-P", "SA-C", "SA-0"):
    row = [a.ljust(8)]
    for w in W:
        r, c, d = by[("B", w, a, None, 1.0)], by[("B", w, "COVER", None, 1.0)], by[("B", w, "DC", None, 1.0)]
        row.append(f"{w}: {f(r)} ({r['F'] / c['F']:.3f} / {r['F'] / d['F']:.3f})")
    P("  " + "   ".join(row))
P("")
P("C. Record-level DP as minibatch-noise inflation s2 -> m s2; '-naive' = V and tau2 use the base s2. ratio to COVER at the same m")
for m in (4.0, 16.0):
    for a in ("COVER", "DC", "SA-X-naive", "SA-C", "SA-C-naive"):
        row = [f"m={int(m)} {a}".ljust(16)]
        for w in W:
            r, c = by[("C", w, a, None, m)], by[("C", w, "COVER", None, m)]
            row.append(f"{w}: {f(r)} ({r['F'] / c['F']:.3f})")
        P("  " + "   ".join(row))
P("")
P("D. Client-level DP (zCDP, delta 1e-5, eps of the always-reporting client; eps 1e6 = clipping only).")
P("   Grid psim.GRID_D: eta_s from 1e-4 to 1.5 (* = smallest/largest eta_s or beta 0.9); [es] = tuned eta_s.")
P("   F and ratio to COVER-DP at the same eps; F0 = no training (eta_s = 0, theta = theta_0) on the eval seed")
for w in W:
    z = by.get(("Z", w, "NONE", None, 1.0))
    F0 = z["F"] if z else float("nan")
    P(f"  world {w}: no-DP COVER {by[('B', w, 'COVER', None, 1.0)]['F']:.5f}  SA-C {by[('B', w, 'SA-C', None, 1.0)]['F']:.5f}"
      f"  no training F0 {F0:.5f}")
    for e in (1e6, 100.0, 30.0, 10.0, 3.0, 1.0):
        c = by[("D", w, "COVER-DP", e, 1.0)]
        row = [f"eps {e:g}".ljust(9), f"COVER-DP {f(c)} [{c['es']:g}] (F/F0 {c['F'] / F0:.3f})"]
        for a in ("SA-C-DP", "SA-C-DPn"):
            r = by[("D", w, a, e, 1.0)]
            row.append(f"{a} {f(r)} [{r['es']:g}] ({r['F'] / c['F']:.3f})")
        P("    " + "   ".join(row))
txt = "\n".join(L)
print(txt)
open(f"{out}/tables.txt", "w").write(txt + "\n")
