"""Analysis for research/d1/prereg_safe2pp2.md. Usage: analyze_safe2.py ROWS.jsonl"""
import json, math, sys
import numpy as np
rows = [json.loads(l) for l in open(sys.argv[1])]
def blow(x):
    if x.get("xent") is None or not math.isfinite(x["xent"]): return True
    base = float(np.dot(x["base_pc"], [0.2] * 5)) if x.get("base_pc") else None
    return base is not None and any(float(np.mean(h[1])) > base for h in x.get("hist", []))
allok = True
for w in ("X", "H", "L"):
    pl = {x["seed"]: x for x in rows if x["world"] == w and x["arm"] == "COVER-rtr2-r0-clip"}
    pp = {x["seed"]: x for x in rows if x["world"] == w and x["arm"] == "COVER-rtr2-r0-clip+PP2"}
    miss = sorted(set(range(216, 236)) - set(pl) | set(range(216, 236)) - set(pp))
    nb = sum(blow(x) for x in pl.values())
    F = np.array([x["xent"] for x in pp.values() if x.get("xent") is not None and math.isfinite(x["xent"])])
    med = float(np.median(F)) if len(F) else float("nan")
    nd = int((F > med + 0.08).sum()) + (len(pp) - len(F))
    q1, q3 = np.percentile(F, [25, 75]) if len(F) else (float("nan"),) * 2
    ok = nb == 0 and nd == 0 and not miss
    allok &= ok
    print(f"{w}: plain n={len(pl)} blow-ups {nb} | PP2 n={len(pp)} median F {med:.4f} degraded {nd} tail {F.max() - med:.4f} "
          f"IQR {q3 - q1:.4f} worst-client mean {np.mean([x['worst'] for x in pp.values()]):.3f} | missing {miss} -> {'PASS' if ok else 'FAIL'}")
print("PREREG SAFE2+PP2: PASS" if allok else "PREREG SAFE2+PP2: FAIL")
