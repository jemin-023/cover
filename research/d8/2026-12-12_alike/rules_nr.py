"""rules_nr.py - applies prereg_nr_smallnet.md as written. usage: python rules_nr.py conf_nr.jsonl [> conf_nr_rules.txt]
Rows from d8_smallnet.py (arms SAFE2, FAN, NR; fixed base 5999; kappa_g recorded in the NR rows)."""
import json
import sys
import numpy as np
from scipy.stats import t as tdist, wilcoxon

DEV_COST = 0.0048          # SAFE2 - FAN, S1, plain, dev mean of dev1 (+0.0074, per-seed base) and dev2 (+0.0022, fixed base)
SEEDS = range(6100, 6140)
rows = [json.loads(l) for l in open(sys.argv[1])]
I = {(r["world"], r["arm"], r["seed"]): r for r in rows}


def d(w, a, b, key="F_plain"):
    out = []
    for s in SEEDS:
        x, y = I.get((w, a, s)), I.get((w, b, s))
        if x is None or y is None:
            continue
        fx = x[key] if x[key] is not None else 10.0
        fy = y[key] if y[key] is not None else 10.0
        out.append(fx - fy)
    return np.array(out)


def desc(x):
    if len(x) < 2:
        return dict(n=len(x), mean=np.nan, hi=np.nan, wins=0, p=np.nan), "n<2"
    hw = float(tdist.ppf(.975, len(x) - 1) * x.std(ddof=1) / len(x) ** .5)
    pv = wilcoxon(x, alternative="less").pvalue if np.any(x != 0) else 1.0
    t = dict(n=len(x), mean=float(x.mean()), lo=float(x.mean()) - hw, hi=float(x.mean()) + hw, wins=int((x < 0).sum()), p=float(pv))
    return t, f"n={t['n']} mean {t['mean']:+.4f} 95%CI [{t['lo']:+.4f}, {t['hi']:+.4f}] wins {t['wins']}/{t['n']} p(<0) {t['p']:.2e}"


ok = {}
kap = {r["kappa_g"] for r in rows if r["arm"] == "NR"}
print(f"D8 small-net rules (prereg_nr_smallnet.md); {len(rows)} rows; kappa_g in NR rows: {kap}")
for w in ("S1", "A1", "S2", "W8"):
    nr = [I[(w, "NR", s)] for s in SEEDS if (w, "NR", s) in I]
    R = np.array([r["R"] for r in nr])
    print(f"  {w}: NR rows {len(nr)}, R min {R.min():.3f} median {np.median(R):.3f} max {R.max():.3f}, gate open (SAFE2) "
          f"{sum(r['ran'] == 'SAFE2' for r in nr)}/{len(nr)}; blow-ups NR {sum(r['blow_plain'] for r in nr)}")
x = d("S1", "NR", "FAN"); t, s = desc(x)
ok["H1"] = t["n"] >= 30 and t["mean"] <= 0.5 * DEV_COST and t["hi"] < DEV_COST
print(f"H1 [S1: NR - FAN <= 0.5 x dev SAFE2 cost {0.5 * DEV_COST:+.4f}, CI upper < {DEV_COST:+.4f}] {s} -> {'PASS' if ok['H1'] else 'FAIL'}")
x = d("S1", "SAFE2", "FAN"); t, s = desc(x)
print(f"   context: S1 SAFE2 - FAN on the same seeds {s} ({'cost present' if t['mean'] > 0 else 'NO cost to remove: H1 uninformative'})")
for w in ("A1", "S2", "W8"):
    x = d(w, "NR", "SAFE2"); t, s = desc(x)
    ok[f"H2-{w}"] = t["n"] >= 30 and t["mean"] <= 0.01 and t["hi"] < 0.02
    print(f"H2-{w} [NR - SAFE2: mean <= +0.01 and CI upper < +0.02] {s} -> {'PASS' if ok[f'H2-{w}'] else 'FAIL'}")
print("secondary (PP2 deployment, no claim):")
for w in ("S1", "A1", "S2", "W8"):
    for a, b in (("NR", "FAN"), ("NR", "SAFE2"), ("SAFE2", "FAN")):
        print(f"   {w} PP2 {a} - {b}: {desc(d(w, a, b, 'F_PP2'))[1]}")
print("PRIMARY:", ok)
print("VERDICT:", "ALL PRIMARY RULES PASS" if all(ok.values()) else "NOT ALL PRIMARY RULES PASS (reported as written)")
