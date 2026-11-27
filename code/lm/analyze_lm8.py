"""analyze_lm8.py - applies the rules of code/results/lm/prereg_lm8.md exactly. Reads code/results/lm/lm8_w*.jsonl
(plain rows; PP2 rows are reported as secondary). Writes code/results/lm/lm8_analysis.txt.
usage: .venv-lm/bin/python code/lm/analyze_lm8.py"""
import glob
import json
import os
import numpy as np
from scipy.stats import wilcoxon, t as tdist

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "lm")
SAFE, COVER, NOVA = "COVER-tr2-clip", "COVER-clip", "FedNova-clip"
SEEDS = range(150, 170)
FAIL = 10.0                 # F_pi of a run with non-finite loss (counts as a blow-up too)
D2_MARGIN = 0.08            # degraded: final F_pi > median of the same arm and world over the 20 seeds + 0.08
GAIN_X = 0.10               # P2: mean gain over FedNova-clip in X
P3_MARGIN = 0.01            # P3: mean(SAFE - COVER) on COVER's non-flagged seeds <= +0.01


def load():
    R = {}
    for f in sorted(glob.glob(os.path.join(RES, "lm8_w*.jsonl"))):
        for line in open(f):
            r = json.loads(line)
            if r["seed"] not in SEEDS:
                continue
            R[(r["world"], r["arm"], r["seed"])] = r
    return R


def F(r):
    x = r.get("xent")
    return FAIL if (x is None or not np.isfinite(x) or r.get("ok") is False) else float(x)


def blowup(r):
    """D1: non-finite run, or any evaluated round whose mean test loss exceeds the untrained model's (round 0)."""
    if r.get("ok") is False or not np.isfinite(r.get("xent", np.inf)):
        return True
    base = float(np.mean(r["base_pc"]))
    return any(float(np.mean(c)) > base for _, c in r["hist"])


def flags(R, world, arm):
    rows = {s: R[(world, arm, s)] for s in SEEDS if (world, arm, s) in R}
    if not rows:
        return {}, {}, np.nan
    med = float(np.median([F(r) for r in rows.values()]))
    d1 = {s: blowup(r) for s, r in rows.items()}
    d2 = {s: F(r) > med + D2_MARGIN for s, r in rows.items()}
    return d1, d2, med


def paired(R, world, a, b, seeds):
    d = np.array([F(R[(world, a, s)]) - F(R[(world, b, s)]) for s in seeds
                  if (world, a, s) in R and (world, b, s) in R])
    if len(d) == 0:
        return None
    p = wilcoxon(d, alternative="less", method="exact").pvalue if np.any(d != 0) else 1.0
    hw = float(tdist.ppf(.975, len(d) - 1) * d.std(ddof=1) / len(d) ** .5) if len(d) > 1 else np.nan
    return dict(n=len(d), mean=float(d.mean()), med=float(np.median(d)), wins=int((d < 0).sum()), p=float(p),
                ci=(float(d.mean()) - hw, float(d.mean()) + hw))


def fmt(t):
    return "missing" if t is None else (f"n={t['n']:2d} mean {t['mean']:+.4f} median {t['med']:+.4f} wins {t['wins']}/"
                                        f"{t['n']} p(one-sided Wilcoxon, <0) {t['p']:.2e} "
                                        f"95%CI [{t['ci'][0]:+.4f}, {t['ci'][1]:+.4f}]")


def main():
    R = load()
    out = [f"LM8 analysis (prereg_lm8.md); {len(R)} rows (plain + PP2), seeds {SEEDS.start}-{SEEDS.stop - 1}.",
           f"SAFE = {SAFE}; D1 = blow-up (an eval mark above the untrained loss, or non-finite); "
           f"D2 = F_pi > arm/world median + {D2_MARGIN}."]
    worlds = [w for w in ("X", "H", "S1") if any(k[0] == w for k in R)]
    verdict = {}
    fl = {}
    for w in worlds:
        out.append(f"\n== world {w}")
        for a in (SAFE, COVER, NOVA):
            d1, d2, med = flags(R, w, a)
            fl[(w, a)] = (d1, d2)
            n = len(d1)
            out.append(f"  {a:16s} n={n:2d} median F {med:.4f}  D1 {sum(d1.values())} {sorted(s for s in d1 if d1[s])}"
                       f"  D2 {sum(d2.values())} {sorted(s for s in d2 if d2[s])}")
        complete = all(len(fl[(w, a)][0]) == 20 for a in (SAFE, COVER, NOVA))
        out.append(f"  complete (20 seeds x 3 arms): {complete}")
        if w in ("X", "H"):
            d1, d2 = fl[(w, SAFE)]
            p1 = complete and sum(d1.values()) == 0 and sum(d2.values()) == 0
            verdict[f"P1-{w}"] = p1
            out.append(f"  P1-{w} (SAFE: 0 blow-ups and 0 degraded runs of 20): {'PASS' if p1 else 'FAIL'}")
            c1, c2 = fl[(w, COVER)]
            ok_seeds = [s for s in SEEDS if s in c1 and not c1[s] and not c2[s]]
            t3 = paired(R, w, SAFE, COVER, ok_seeds)
            p3 = complete and t3 is not None and t3["mean"] <= P3_MARGIN
            verdict[f"P3-{w}"] = p3
            out.append(f"  P3-{w} (SAFE - COVER-clip on COVER's {len(ok_seeds)} non-flagged seeds, mean <= +{P3_MARGIN}): "
                       f"{fmt(t3)} -> {'PASS' if p3 else 'FAIL'}")
        t2 = paired(R, w, SAFE, NOVA, SEEDS)
        if w == "X":
            p2 = complete and t2 is not None and t2["mean"] <= -GAIN_X and t2["p"] < .05
            verdict["P2-X"] = p2
            out.append(f"  P2-X (SAFE - FedNova-clip, mean <= -{GAIN_X}, p < .05): {fmt(t2)} -> {'PASS' if p2 else 'FAIL'}")
        else:
            out.append(f"  [secondary] SAFE - FedNova-clip: {fmt(t2)}")
        out.append(f"  [secondary] SAFE - COVER-clip, all seeds: {fmt(paired(R, w, SAFE, COVER, SEEDS))}")
        out.append(f"  [secondary] COVER-clip - FedNova-clip, all seeds: {fmt(paired(R, w, COVER, NOVA, SEEDS))}")
        pp = paired(R, w, SAFE + "+PP2", COVER + "+PP2", SEEDS)
        out.append(f"  [secondary] PP2 rows, SAFE+PP2 - COVER-clip+PP2: {fmt(pp)}")
        binds = [sum(1 for e in R[(w, SAFE, s)].get("sg", []) if e[4] < 1.0) for s in SEEDS if (w, SAFE, s) in R]
        if binds:
            out.append(f"  [secondary] trust region binds in {np.mean(binds):.1f} of 40 rounds per run "
                       f"(min {min(binds)}, max {max(binds)})")
    out.append("\nPrimary rules: P1-X, P1-H (stability), P2-X (gain over FedNova-clip), P3-X, P3-H (no cost vs COVER-clip).")
    for k in ("P1-X", "P1-H", "P2-X", "P3-X", "P3-H"):
        out.append(f"  {k}: {'PASS' if verdict.get(k) else 'FAIL'}")
    allp = all(verdict.get(k) for k in ("P1-X", "P1-H", "P2-X", "P3-X", "P3-H"))
    out.append(f"VERDICT: {'ALL PRIMARY RULES PASS - the trust region is adopted as the COVER server default' if allp else 'NOT ALL PRIMARY RULES PASS (reported as written)'}")
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(RES, "lm8_analysis.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
