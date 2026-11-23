"""Applies the preregistered rules of LM3 (prereg_lm3.md: L1-L3) and LM4/LM5 (prereg_lm4_lm5.md incl. ADDENDUM 1: N1, P1, P2)
literally to code/results/lm/{lm3,lm4,lm5}_w*.jsonl.   Usage:
    .venv-lm/bin/python code/lm/analyze_lm345.py [> code/results/lm/lm345_analysis.txt]

Delta = COVER-clip - FedNova-clip, per seed, F_pi (nats/token; lower is better), F_pi = row["xent"] (mean held-out CE of the
last 4 evals); weak-client CE = row["weak"] (clients 3, 4).  A pair is formed ONLY from two rows of the same machine file
(ADDENDUM 1): machine = file suffix  d0 -> d1 (A400, bf16), L0 -> laptop (4050, bf16), k00/k10 -> Kaggle (T4, fp16).
A diverged COVER-clip run counts as a loss (Delta = +inf, rank-test stand-in BIG); a diverged FedNova-clip run as a win.
"""
import glob
import json
import os
import re
import numpy as np
from scipy import stats

RES = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "lm"))
SEEDS = list(range(80, 100))
A, B = "COVER-clip", "FedNova-clip"
BIG = 1e6
MACH = {"d": "d1", "L": "laptop", "k": "kaggle"}


def machine(fname):
    m = re.search(r"_w([a-zA-Z]+)\d*\.jsonl$", fname)
    return MACH.get(m.group(1), m.group(1)) if m else "?"


def load(tag):
    """-> {(machine, world, arm, seed): row}; duplicates keep the first row and are reported."""
    out, dup = {}, []
    for f in sorted(glob.glob(os.path.join(RES, f"{tag}_w*.jsonl"))):
        mach = machine(os.path.basename(f))
        for line in open(f):
            r = json.loads(line)
            k = (mach, r["world"], r["arm"], r["seed"])
            if k in out:
                dup.append(k)
            else:
                out[k] = r
    return out, dup


def x(r, key="xent"):
    return r[key] if r.get("ok", True) and np.isfinite(r.get(key, np.inf)) else np.inf


def deltas(rows, world, key="xent", machines=None):
    """paired deltas {seed: delta} within machine; also returns {seed: machine}"""
    d, who = {}, {}
    for (mach, w, arm, sd), ra in rows.items():
        if w != world or arm != A or (machines and mach not in machines):
            continue
        rb = rows.get((mach, w, B, sd))
        if rb is None or sd not in SEEDS:
            continue
        xa, xb = x(ra, key), x(rb, key)
        d[sd] = 0.0 if np.isinf(xa) and np.isinf(xb) else xa - xb
        who[sd] = mach
    return d, who


def arr(d):
    return np.array([d[s] for s in sorted(d)])


def boot(fin, n=20000):
    rng = np.random.default_rng(20261123)
    b = fin[rng.integers(0, len(fin), (n, len(fin)))].mean(1)
    return np.percentile(b, 2.5), np.percentile(b, 97.5)


def wil(d, alt):
    dd = np.where(np.isfinite(d), d, np.sign(d) * BIG)
    return stats.wilcoxon(dd, alternative=alt).pvalue if np.any(dd != 0) else 1.0


def describe(d):
    if not len(d):
        return "n=0"
    fin = d[np.isfinite(d)]
    s = f"n={len(d)} mean {d.mean():+.4f} median {np.median(d):+.4f} better {int((d < 0).sum())}/{len(d)}"
    if len(fin) > 2 and fin.std() > 0:
        lo, hi = boot(fin)
        s += f" boot95 [{lo:+.4f},{hi:+.4f}]"
    if not np.all(np.isfinite(d)):
        s += f" ({int((~np.isfinite(d)).sum())} diverged)"
    return s


def blowups(rows, world, machines=None):
    nonfinite, strict, n = [], [], 0
    for (mach, w, arm, sd), r in rows.items():
        if w != world or arm != A or sd not in SEEDS or (machines and mach not in machines):
            continue
        n += 1
        if not r.get("ok", True) or not np.isfinite(r.get("xent", np.inf)):
            nonfinite.append(sd)
        if not r.get("ok", True) or any(np.mean(c) > np.mean(r["base_pc"]) for _, c in r["hist"]):
            strict.append(sd)
    return sorted(nonfinite), sorted(strict), n


def per_machine(rows, world, key="xent"):
    d, who = deltas(rows, world, key)
    lines = []
    for m in sorted(set(who.values())):
        dm = np.array([d[s] for s in sorted(d) if who[s] == m])
        seeds = [s for s in sorted(d) if who[s] == m]
        lines.append(f"    {m:7s} seeds {seeds[0]}-{seeds[-1]} {describe(dm)}")
    return lines


def main():
    N_MIN = 10
    # ------------------------------------------------------------------ LM3
    rows, dup = load("lm3")
    print("=" * 100 + "\nLM3  X, COVER-clip vs FedNova-clip, seeds 80-99  (prereg_lm3.md)")
    if dup:
        print(f"  WARNING duplicate rows ignored: {dup}")
    d, _ = deltas(rows, "X")
    dv = arr(d)
    print("  F_pi:", describe(dv))
    if len(dv) < N_MIN:
        print(f"  INCOMPLETE: n={len(dv)} < {N_MIN}; no verdict")
    else:
        p1 = wil(dv, "less")
        L1 = dv.mean() < 0 and (dv < 0).mean() >= 0.70 and p1 < 0.05
        print(f"  L1 (mean<0, >=70% better, one-sided Wilcoxon p<.05): mean {dv.mean():+.4f}, better {(dv < 0).mean():.0%}, "
              f"p {p1:.3g}  -> {'PASS' if L1 else 'FAIL'}")
        dw, _ = deltas(rows, "X", key="weak")
        dwv = arr(dw)
        p2 = wil(dwv, "less")
        L2 = dwv.mean() < 0 and p2 < 0.05
        print(f"  L2 weak-client CE: {describe(dwv)}  one-sided p {p2:.3g} -> {'PASS' if L2 else 'FAIL'}")
        bn, bs, n = blowups(rows, "X")
        L3 = len(bn) <= 1
        print(f"  L3 COVER-clip non-finite runs {len(bn)}/{n} {bn} -> {'PASS' if L3 else 'FAIL'}"
              f"   (stricter LM2 definition, any eval above pretrained: {len(bs)} {bs})")
        print(f"  LM3 overall: {'ALL PASS' if (L1 and L2 and L3) else 'NOT all pass'}  [L1 {L1}, L2 {L2}, L3 {L3}]")
        for r_ in per_machine(rows, "X"):
            print(r_)
        wd = np.array([rows[("d1", "X", A, s)]["worst"] - rows[("d1", "X", B, s)]["worst"] for s in sorted(d)
                       if ("d1", "X", A, s) in rows and ("d1", "X", B, s) in rows])
        print(f"  (no rule) worst-client CE Delta: {describe(wd)}")
        secs = [r["secs"] for r in rows.values()]
        print(f"  (no rule) run time per arm: mean {np.mean(secs):.0f}s")

    # ------------------------------------------------------------------ LM5
    rows, dup = load("lm5")
    print("=" * 100 + "\nLM5  X, reach sketch, COVER-clip vs FedNova-clip, seeds 80-99  (prereg_lm4_lm5.md)")
    if dup:
        print(f"  WARNING duplicate rows ignored: {dup}")
    d, _ = deltas(rows, "X")
    dv = arr(d)
    print("  F_pi:", describe(dv))
    if len(dv) < N_MIN:
        print(f"  INCOMPLETE: n={len(dv)} < {N_MIN}; no verdict")
    else:
        p1 = wil(dv, "less")
        P1 = dv.mean() < 0 and (dv < 0).mean() >= 0.70 and p1 < 0.05
        print(f"  P1: mean {dv.mean():+.4f}, better {(dv < 0).mean():.0%}, one-sided Wilcoxon p {p1:.3g} -> "
              f"{'PASS' if P1 else 'FAIL'}")
        bn, bs, n = blowups(rows, "X")
        P2 = len(bn) <= 1
        print(f"  P2 COVER-clip blow-ups (non-finite) {len(bn)}/{n} {bn} -> {'PASS' if P2 else 'FAIL'}"
              f"   (stricter definition: {len(bs)} {bs})")
        for r_ in per_machine(rows, "X"):
            print(r_)

    # ------------------------------------------------------------------ LM4
    rows, dup = load("lm4")
    print("=" * 100 + "\nLM4  no-regret test, sketch all, COVER-clip vs FedNova-clip, seeds 80-99  (N1: mean Delta <= +0.005)")
    if dup:
        print(f"  WARNING duplicate rows ignored: {dup}")
    for w in ("H", "S1"):
        d, who = deltas(rows, w)
        dv = arr(d)
        print(f"  world {w}: pooled {describe(dv)}")
        if len(dv) < N_MIN:
            print(f"    INCOMPLETE: n={len(dv)} < {N_MIN}; no verdict")
            continue
        N1 = dv.mean() <= 0.005
        print(f"    N1 (pooled): mean {dv.mean():+.4f} vs bound +0.005 -> {'PASS' if N1 else 'FAIL'};"
              f"  two-sided Wilcoxon p {wil(dv, 'two-sided'):.3g}")
        for r_ in per_machine(rows, w):
            print(r_)
        d1 = np.array([d[s] for s in sorted(d) if who[s] == "d1"])
        if len(d1) >= N_MIN:
            print(f"    d1-only N1: mean {d1.mean():+.4f} -> {'PASS' if d1.mean() <= 0.005 else 'FAIL'}")
        means = {m: np.mean([d[s] for s in d if who[s] == m]) for m in set(who.values())}
        if len({np.sign(v) for v in means.values()}) > 1:
            print("    NOTE: per-machine mean Delta disagree in sign -> pooled verdict is machine-dependent (ADDENDUM 1)")
        bn, bs, n = blowups(rows, w)
        print(f"    COVER-clip non-finite runs {len(bn)}/{n} {bn}; stricter definition {len(bs)} {bs}")
        for r_ in [("worst-client CE", "worst"), ("weak-client CE", "weak")]:
            dd, _ = deltas(rows, w, key=r_[1])
            print(f"    (no rule) {r_[0]} Delta: {describe(arr(dd))}")


if __name__ == "__main__":
    main()
