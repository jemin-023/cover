"""Analysis for prereg_d4.md. Usage: analyze_d4.py gate SMOKE.jsonl  |  analyze_d4.py confirm CONF.jsonl
gate exits 0 if the stage-1 gate passes, 1 otherwise."""
import json, math, sys
import numpy as np

def load(p):
    rows = {}
    for l in open(p):
        r = json.loads(l); rows[(r["world"], r["arm"], r["seed"])] = r
    return rows

def ok(r):
    return r is not None and not r.get("nan") and r.get("xent") is not None and math.isfinite(r["xent"])

def pairs(rows, w, key, a="COVER-clip-r4", b="COVER-clip-r8"):
    seeds = sorted({s for (ww, _, s) in rows if ww == w})
    d, bad_r4, dropped = [], 0, 0
    for s in seeds:
        ra, rb = rows.get((w, a, s)), rows.get((w, b, s))
        if ra is None or rb is None:
            continue
        if not ok(rb): dropped += 1; continue
        if not ok(ra): bad_r4 += 1; continue
        d.append(ra[key] - rb[key])
    return np.array(d), bad_r4, dropped

def ub(d, B=10000):
    rng = np.random.default_rng(0)
    m = rng.choice(d, (B, len(d))).mean(1)
    return float(np.quantile(m, 0.95))

def report(name, d):
    if len(d) == 0:
        return f"{name}: n=0 (no pairs)"
    return (f"{name}: n={len(d)} mean {d.mean():+.4f} median {np.median(d):+.4f} wins(<0) {int((d < 0).sum())}/{len(d)} "
            f"one-sided 95% UB {ub(d):+.4f}")

mode, path = sys.argv[1], sys.argv[2]
rows = load(path)
if mode == "gate":
    xs = [r["xent"] for (w, a, s), r in rows.items() if w == "X" and a == "COVER-clip-r8" and ok(r)]
    ga = len(xs) > 0 and 2.78 <= float(np.mean(xs)) <= 2.95
    gb = all(ok(r) for (w, a, s), r in rows.items() if a == "COVER-clip-r4")
    d, _, _ = pairs(rows, "X", "weak")
    gc = len(d) > 0 and d.mean() <= 0.05
    print(f"gate (a) X COVER-clip mean F {np.mean(xs):.4f} in [2.78, 2.95]: {ga}; (b) r4 all finite: {gb}; "
          f"(c) X weak(r4-r8) mean {d.mean():+.4f} <= 0.05: {gc}")
    for w in ("X", "S1"):
        for a in ("COVER-clip-r4", "COVER-clip-r2"):
            for k in ("xent", "weak"):
                dd, _, _ = pairs(rows, w, k, a=a)
                if len(dd): print("  dev " + report(f"{w} {k} {a}-r8", dd))
    print("GATE PASS" if ga and gb and gc else "GATE FAIL")
    sys.exit(0 if ga and gb and gc else 1)
else:
    d, bad, drop = pairs(rows, "X", "weak")
    p1 = bad == 0 and len(d) > 0 and ub(d) < 0.05
    print(report("P1 X weak r4-r8", d) + f"  (non-finite r4 {bad}, dropped pairs {drop}) -> {'MET' if p1 else 'NOT MET'}")
    p2 = True
    for w in ("X", "H", "S1"):
        d, bad, drop = pairs(rows, w, "xent")
        m = bad == 0 and len(d) > 0 and ub(d) < 0.02
        p2 &= m
        print(report(f"P2 {w} F r4-r8", d) + f"  (non-finite r4 {bad}, dropped {drop}) -> {'MET' if m else 'NOT MET'}")
    d, _, _ = pairs(rows, "S1", "xent")
    print(report("P3 (exploratory) S1 F r4-r8", d) + f" -> {'mean < 0' if len(d) and d.mean() < 0 else 'mean >= 0'}")
    print("PREREG D4: PASS" if p1 and p2 else "PREREG D4: NOT PASS")
