"""analyze_lm7.py - applies the rules of code/results/lm/prereg_lm7.md exactly. Reads code/results/lm/lm7_w*.jsonl.
Writes code/results/lm/lm7_analysis.txt.   usage: .venv-lm/bin/python code/lm/analyze_lm7.py"""
import glob
import json
import os
import numpy as np
from scipy.stats import wilcoxon

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "lm")
FAIL = 10.0


def load():
    F = {}
    for f in sorted(glob.glob(os.path.join(RES, "lm7_w*.jsonl"))):
        for line in open(f):
            r = json.loads(line)
            x = r.get("xent")
            x = FAIL if (x is None or not np.isfinite(x) or r.get("ok") is False) else float(x)
            F[(r["world"], r["arm"], r["seed"])] = x
    return F


def test(F, world, a, b, seeds):
    pairs = [(F[(world, a, s)], F[(world, b, s)]) for s in seeds if (world, a, s) in F and (world, b, s) in F]
    d = np.array([p - q for p, q in pairs])
    if len(d) == 0:
        return None
    p = wilcoxon(d, alternative="less", method="exact").pvalue if np.any(d != 0) else 1.0
    return dict(n=len(d), mean=float(d.mean()), wins=int((d < 0).sum()), p=float(p),
                ci=(float(d.mean() - 2.093 * d.std(ddof=1) / len(d) ** .5) if len(d) > 1 else np.nan,
                    float(d.mean() + 2.093 * d.std(ddof=1) / len(d) ** .5) if len(d) > 1 else np.nan))


def fmt(t):
    return "missing" if t is None else (f"n={t['n']:2d} mean {t['mean']:+.4f} wins {t['wins']}/{t['n']} p {t['p']:.2e} "
                                        f"95%CI [{t['ci'][0]:+.4f}, {t['ci'][1]:+.4f}]")


def main():
    F = load()
    S20, S10 = range(130, 150), range(130, 140)
    out = [f"LM7 analysis (prereg_lm7.md); {len(F)} rows. d1 = COVER-clip+PP2 - COVER-clip; d2 = COVER-clip+PP2 - FedNova-clip"]
    P1 = {w: test(F, w, "COVER-clip+PP2", "COVER-clip", S20) for w in ("X", "H", "S1")}
    ok = {w: t for w, t in P1.items() if t is not None}
    order = sorted(ok, key=lambda w: ok[w]["p"])
    m = len(order)
    holm, prev = {}, 0.0
    for i, w in enumerate(order):
        prev = max(prev, min(1.0, (m - i) * ok[w]["p"]))
        holm[w] = prev
    out.append("\nPrimary family (Holm over X, H, S1):")
    for w in ("X", "H", "S1"):
        t = P1[w]
        v = t is not None and t["n"] == 20 and t["mean"] < 0 and holm[w] < .05
        out.append(f"  P1-{w}: {fmt(t)}  Holm p {holm.get(w, float('nan')):.2e}  -> {'PASS' if v else 'FAIL'}")
    t = test(F, "X", "COVER-clip+PP2", "FedNova-clip", S20)
    v = t is not None and t["n"] == 20 and t["mean"] <= -0.10 and t["p"] < .05
    out.append(f"  P2-X : {fmt(t)}  -> {'PASS' if v else 'FAIL'} (needs mean <= -0.10, p < .05)")
    for w in ("H", "S1"):
        t = test(F, w, "COVER-clip+PP2", "FedNova-clip", S20)
        v = t is not None and t["n"] == 20 and t["mean"] <= 0.015
        out.append(f"  N-{w:2s}: {fmt(t)}  -> {'PASS' if v else 'FAIL'} (needs mean <= +0.015)")
    out.append("\nSecondary (n = 10):")
    for w in ("Q", "L"):
        t = test(F, w, "COVER-clip+PP2", "COVER-clip", S10)
        v = t is not None and t["n"] == 10 and t["mean"] < 0 and t["p"] < .05
        out.append(f"  S-{w}: d1 {fmt(t)}  -> {'PASS' if v else 'FAIL'}")
        out.append(f"       d2 {fmt(test(F, w, 'COVER-clip+PP2', 'FedNova-clip', S10))}  (reported)")
    out.append("\nAlso reported: COVER-clip (plain) - FedNova-clip, per world:")
    for w, S in (("X", S20), ("H", S20), ("S1", S20), ("Q", S10), ("L", S10)):
        out.append(f"  {w:2s}: {fmt(test(F, w, 'COVER-clip', 'FedNova-clip', S))}")
    txt = "\n".join(out)
    open(os.path.join(RES, "lm7_analysis.txt"), "w").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
