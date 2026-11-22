"""Apply the preregistered rules of code/results/dfc/prereg_sn80.md to conf_sn80.json."""
import json
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "..", "results", "dfc", "conf_sn80.json")))
get = {(r["world"], r["arm"], r["deploy"], r["seed"]): r for r in D["runs"]}
worlds = ["S2", "REV", "S1", "O", "L"]
seeds = range(80, 100)
C = ("EBDFC-W-g0.5", "PP2")


def diffs(w, a, b, key="xent"):
    out = []
    for s in seeds:
        x, y = get[(w,) + a + (s,)], get[(w,) + b + (s,)]
        out.append((x.get(key, np.nan) - y.get(key, np.nan)))
    return np.array(out)


p1 = p2 = 0
p3 = True
print("world |  C-SN - COVER: mean xent (better/20), median | C-SN - (COVER+PP2): mean, median | worst-acc diff")
for w in worlds:
    d1, d2 = diffs(w, C, ("COVER", "plain")), diffs(w, C, ("COVER", "PP2"))
    dw = diffs(w, C, ("COVER", "plain"), "worst")
    div = sum(1 for s in seeds if "xent" not in get[(w,) + C + (s,)])
    ok1 = d1.mean() < 0 and (d1 < 0).sum() >= 14
    p1 += ok1; p2 += d2.mean() < 0
    if d1.mean() > 0.01 or div:
        p3 = False
    print(f"{w:4s}  {d1.mean():+.4f} ({(d1 < 0).sum():2d}/20) med {np.median(d1):+.4f} {'P1 ok' if ok1 else 'P1 no'} | "
          f"{d2.mean():+.4f} med {np.median(d2):+.4f} | {dw.mean():+.4f} ({(dw > 0).sum()}/20)  diverged {div}")
print(f"P1: {p1}/5 worlds (need >= 4) -> {'PASS' if p1 >= 4 else 'FAIL'}")
print(f"P2: {p2}/5 worlds (need >= 4) -> {'PASS' if p2 >= 4 else 'FAIL'}")
print(f"P3: {'PASS' if p3 else 'FAIL'}")
print("\nreported without a rule (vs COVER plain, mean xent diff, better/20):")
for a in [("EBDFC-W-g0.5", "plain"), ("EBDFC-g0.5", "plain"), ("EBDFC-g0.5", "PP2"), ("COVER", "PP2")]:
    print(f"  {a[0]:13s} {a[1]:5s} " + "  ".join(
        f"{w} {diffs(w, a, ('COVER', 'plain')).mean():+.4f} ({(diffs(w, a, ('COVER', 'plain')) < 0).sum()})" for w in worlds))
