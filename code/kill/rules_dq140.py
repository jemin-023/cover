"""Apply code/results/dq/prereg_dq140.md mechanically.  usage: python rules_dq140.py conf140.json
Candidate DQ = EBDFC-k0.4-dq-tz (PP2) [COVER+DC+DQ]; DC = EBDFC-k0.4 (PP2) [COVER+DC]; CDQ = COVER-dq (PP2) [COVER+DQ];
REF = COVER (PP2) [COVER+PP2].  Δ = arm − comparator per seed (xent, lower is better).
Divergence (prereg §4): a diverged candidate run (missing xent) FAILS every rule that involves that arm in that world;
a diverged comparator run with a finite candidate run counts as a seed where the candidate is better and is left out
of the mean and of the Wilcoxon test."""
import sys
import json
import numpy as np
from scipy.stats import wilcoxon

D = json.load(open(sys.argv[1]))
get = {(r["world"], r["arm"], r["deploy"], r["seed"]): r for r in D["runs"]}
seeds = sorted({r["seed"] for r in D["runs"]})
WORLDS = ["S2", "REV", "S1", "O", "L", "Q", "Q0", "QS"]
DQ, DC, CDQ, REF = ("EBDFC-k0.4-dq-tz", "PP2"), ("EBDFC-k0.4", "PP2"), ("COVER-dq", "PP2"), ("COVER", "PP2")


def pair(w, a, b, key="xent"):
    """-> dict(n, mean, better, d (finite pairs), cand_div, comp_div)"""
    d, better, cdiv, rdiv = [], 0, 0, 0
    for s in seeds:
        x, y = get[(w,) + a + (s,)], get[(w,) + b + (s,)]
        fx, fy = key in x, key in y
        if not fx:
            cdiv += 1
        elif not fy:
            rdiv += 1; better += 1
        else:
            dd = x[key] - y[key]; d.append(dd); better += (dd < 0) if key == "xent" else (dd > 0)
    return dict(mean=float(np.mean(d)) if d else float("nan"), sd=float(np.std(d)) if d else float("nan"),
                better=better, n=len(seeds), d=d, cdiv=cdiv, rdiv=rdiv)


def pstr(p):
    return (f"Δ {p['mean']:+.4f} ± {p['sd']:.4f}, better {p['better']}/{p['n']}"
            + (f", CANDIDATE DIVERGED x{p['cdiv']}" if p["cdiv"] else "") + (f", comparator diverged x{p['rdiv']}" if p["rdiv"] else ""))


print(f"seeds {seeds[0]}..{seeds[-1]} ({len(seeds)}); worlds {WORLDS}\n")
# R1
ps = {}
for w in ("Q", "Q0"):
    p = pair(w, DQ, DC)
    p["wil"] = wilcoxon(p["d"], alternative="less").pvalue if len(p["d"]) >= 5 else 1.0
    ps[w] = p
order = sorted(ps, key=lambda w: ps[w]["wil"])
holm = {}
for i, w in enumerate(order):                      # Holm step-down, alpha .05, m = 2
    holm[w] = ps[w]["wil"] <= 0.05 / (2 - i) and all(holm[v] for v in order[:i])
r1 = True
for w in ("Q", "Q0"):
    p = ps[w]
    ok = p["cdiv"] == 0 and p["mean"] <= -0.03 and p["better"] >= 15 and holm[w]
    r1 &= ok
    print(f"R1 {w:3s} COVER+DC+DQ vs COVER+DC (PP2): {pstr(p)}, Wilcoxon one-sided p = {p['wil']:.2e}, "
          f"Holm {'reject' if holm[w] else 'keep'} -> {'ok' if ok else 'FAIL'}")
print(f"R1 -> {'PASS' if r1 else 'FAIL'}\n")
# R2
r2 = True
for w in [w for w in WORLDS if w not in ("Q", "Q0")]:
    p = pair(w, DQ, DC)
    ok = p["cdiv"] == 0 and p["mean"] <= 0.02
    r2 &= ok
    p["wil"] = wilcoxon(p["d"]).pvalue if len(p["d"]) >= 5 and any(p["d"]) else 1.0
    print(f"R2 {w:3s} COVER+DC+DQ vs COVER+DC (PP2): {pstr(p)}, Wilcoxon two-sided p = {p['wil']:.3f} -> {'ok' if ok else 'FAIL'}")
print(f"R2 -> {'PASS' if r2 else 'FAIL'}\n")
# R3
r3 = True
for w in WORLDS:
    p = pair(w, CDQ, REF)
    ok = p["cdiv"] == 0 and p["mean"] <= 0.01
    r3 &= ok
    p["wil"] = wilcoxon(p["d"]).pvalue if len(p["d"]) >= 5 and any(p["d"]) else 1.0
    print(f"R3 {w:3s} COVER+DQ vs COVER+PP2: {pstr(p)}, Wilcoxon two-sided p = {p['wil']:.3f} -> {'ok' if ok else 'FAIL'}")
print(f"R3 -> {'PASS' if r3 else 'FAIL'}\n")
# Reported, no rule
print("Reported (no rule):")
for w in WORLDS:
    a = pair(w, DQ, REF); b = pair(w, DC, REF); c = pair(w, DQ, DC, "worst"); e = pair(w, CDQ, REF, "worst")
    f = pair(w, ("EBDFC-k0.4-dq-tz", "plain"), ("COVER", "plain")); g = pair(w, ("COVER-dq", "plain"), ("COVER", "plain"))
    print(f"  {w:3s} vs COVER+PP2: DC+DQ {a['mean']:+.4f} ({a['better']}), DC {b['mean']:+.4f} ({b['better']}) | "
          f"worst-acc DC+DQ−DC {c['mean']:+.4f}, COVER+DQ−COVER+PP2 {e['mean']:+.4f} | plain vs COVER plain: "
          f"DC+DQ {f['mean']:+.4f} ({f['better']}), COVER+DQ {g['mean']:+.4f} ({g['better']})")
print(f"\nSUMMARY: R1 {'PASS' if r1 else 'FAIL'}, R2 {'PASS' if r2 else 'FAIL'}, R3 {'PASS' if r3 else 'FAIL'}; "
      f"COVER+DC+DQ confirmed iff R1 and R2; COVER+DQ confirmed safe iff R3.")
