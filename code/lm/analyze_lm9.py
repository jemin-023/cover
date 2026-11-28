"""analyze_lm9.py - applies the rules of code/results/lm/prereg_lm9.md exactly. Reads code/results/lm/lm9_w*.jsonl
(plain rows; PP2 rows are reported as secondary). Writes code/results/lm/lm9_analysis.txt.
Flag code (D1, D2, F, paired test) is the same as analyze_lm8.py.
usage: .venv-lm/bin/python code/lm/analyze_lm9.py"""
import glob
import json
import os
import numpy as np
from scipy.stats import wilcoxon, t as tdist

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "lm")
SAFE2, TR2, NOVA, NAIVE = "COVER-rtr2-r0-clip", "COVER-tr2-clip", "FedNova-clip", "FedAvg-n"
ARMS = (SAFE2, TR2, NOVA, NAIVE)
SEEDS = range(170, 190)     # every world, n = 20
PRIMARY = ("X", "H", "L")   # worlds with primary rules (P1/P3 in X and H; P2 in X; P4 in X and L)
SECONDARY = ("Q", "S1")
FAIL = 10.0                 # F_pi of a run with non-finite loss (counts as a blow-up too)
D2_MARGIN = 0.08            # degraded: F_pi > median of the same arm and world over the 20 seeds + 0.08
GAIN_X = 0.10               # P2: mean gain over FedNova-clip in X
P3_MARGIN = 0.01            # P3: mean(SAFE2 - COVER-tr2-clip) on COVER-tr2-clip's non-flagged seeds <= +0.01


def load():
    R = {}
    for f in sorted(glob.glob(os.path.join(RES, "lm9_w*.jsonl"))):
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


def pf(b):
    return "PASS" if b else "FAIL"


def main():
    R = load()
    out = [f"LM9 analysis (prereg_lm9.md); {len(R)} rows (plain + PP2), seeds {SEEDS.start}-{SEEDS.stop - 1}.",
           f"SAFE2 = {SAFE2}; D1 = blow-up (an eval mark above the untrained loss, or non-finite); "
           f"D2 = F_pi > arm/world median + {D2_MARGIN}."]
    verdict = {}
    for w in PRIMARY + SECONDARY:
        if not any(k[0] == w for k in R):
            out.append(f"\n== world {w}: no rows")
            continue
        prim = w in PRIMARY
        out.append(f"\n== world {w} ({'primary' if prim else 'secondary'})")
        fl = {}
        for a in ARMS:
            d1, d2, med = flags(R, w, a)
            fl[a] = (d1, d2)
            out.append(f"  {a:18s} n={len(d1):2d} median F {med:.4f}  D1 {sum(d1.values())} "
                       f"{sorted(s for s in d1 if d1[s])}  D2 {sum(d2.values())} {sorted(s for s in d2 if d2[s])}")
        complete = all(len(fl[a][0]) == len(SEEDS) for a in ARMS)
        out.append(f"  complete ({len(SEEDS)} seeds x {len(ARMS)} arms): {complete}")
        tag = "" if w in ("X", "H") else "[secondary] "
        # P1 (stability) and P3 (no cost vs COVER-tr2-clip where it was fine): primary in X and H
        d1, d2 = fl[SAFE2]
        p1 = complete and sum(d1.values()) == 0 and sum(d2.values()) == 0
        c1, c2 = fl[TR2]
        ok_seeds = [s for s in SEEDS if s in c1 and not c1[s] and not c2[s]]
        t3 = paired(R, w, SAFE2, TR2, ok_seeds)
        p3 = complete and t3 is not None and t3["mean"] <= P3_MARGIN
        out.append(f"  {tag}P1-{w} (SAFE2: 0 blow-ups and 0 degraded runs of {len(SEEDS)}): {pf(p1)}")
        out.append(f"  {tag}P3-{w} (SAFE2 - COVER-tr2-clip on its {len(ok_seeds)} non-flagged seeds, mean <= "
                   f"+{P3_MARGIN}): {fmt(t3)} -> {pf(p3)}")
        if w in ("X", "H"):
            verdict[f"P1-{w}"] = p1
            verdict[f"P3-{w}"] = p3
        # P2 (gain over FedNova-clip): primary in X
        t2 = paired(R, w, SAFE2, NOVA, SEEDS)
        if w == "X":
            p2 = complete and t2 is not None and t2["mean"] <= -GAIN_X and t2["p"] < .05
            verdict["P2-X"] = p2
            out.append(f"  P2-X (SAFE2 - FedNova-clip, mean <= -{GAIN_X}, p < .05): {fmt(t2)} -> {pf(p2)}")
        else:
            out.append(f"  [secondary] SAFE2 - FedNova-clip: {fmt(t2)}")
        # P4 (beats naive FedAvg-n): primary in X and L
        t4 = paired(R, w, SAFE2, NAIVE, SEEDS)
        if w in ("X", "L"):
            p4 = complete and t4 is not None and t4["mean"] < 0 and t4["p"] < .05
            verdict[f"P4-{w}"] = p4
            out.append(f"  P4-{w} (SAFE2 - FedAvg-n, mean < 0, p < .05): {fmt(t4)} -> {pf(p4)}")
        else:
            out.append(f"  [secondary] SAFE2 - FedAvg-n: {fmt(t4)}")
        out.append(f"  [secondary] SAFE2 - COVER-tr2-clip, all seeds: {fmt(paired(R, w, SAFE2, TR2, SEEDS))}")
        out.append(f"  [secondary] COVER-tr2-clip - FedNova-clip, all seeds: {fmt(paired(R, w, TR2, NOVA, SEEDS))}")
        out.append(f"  [secondary] PP2 rows, SAFE2+PP2 - COVER-tr2-clip+PP2: "
                   f"{fmt(paired(R, w, SAFE2 + '+PP2', TR2 + '+PP2', SEEDS))}")
        out.append(f"  [secondary] PP2 rows, SAFE2+PP2 - FedAvg-n+PP2: "
                   f"{fmt(paired(R, w, SAFE2 + '+PP2', NAIVE + '+PP2', SEEDS))}")
        out.append(f"  [secondary] PP2 gain, SAFE2+PP2 - SAFE2: {fmt(paired(R, w, SAFE2 + '+PP2', SAFE2, SEEDS))}")
        for a in (SAFE2, TR2):
            runs = [R[(w, a, s)].get("sg", []) for s in SEEDS if (w, a, s) in R]
            binds = [sum(1 for e in sg if e[4] < 1.0) for sg in runs]
            if binds:
                out.append(f"  [secondary] {a}: trust region binds in {np.mean(binds):.1f} of 40 rounds per run "
                           f"(min {min(binds)}, max {max(binds)})")
        r0 = [(sg[0][5], sg[0][2]) for sg in (R[(w, SAFE2, s)].get("sg", []) for s in SEEDS if (w, SAFE2, s) in R)
              if sg and len(sg[0]) > 5 and sg[0][5] is not None]
        if r0:
            ratio = np.array([a / b for a, b in r0])
            out.append(f"  [secondary] round 0: rho_0/u_0 median {np.median(ratio):.3f} (min {ratio.min():.3f}, "
                       f"max {ratio.max():.3f}); round-0 cap 2*rho_0 binds in {int((ratio < .5).sum())}/{len(ratio)} runs")
    keys = ("P1-X", "P1-H", "P2-X", "P3-X", "P3-H", "P4-X", "P4-L")
    out.append("\nPrimary rules: P1-X, P1-H (stability), P2-X (gain over FedNova-clip), P3-X, P3-H (no cost vs "
               "COVER-tr2-clip), P4-X, P4-L (beats naive FedAvg-n).")
    for k in keys:
        out.append(f"  {k}: {pf(verdict.get(k))}")
    allp = all(verdict.get(k) for k in keys)
    out.append(f"VERDICT: {'ALL PRIMARY RULES PASS - SAFE2 is adopted as the COVER server default (spec 3b)' if allp else 'NOT ALL PRIMARY RULES PASS (reported as written)'}")
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(RES, "lm9_analysis.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
