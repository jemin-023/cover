"""LM2 pre-registered criteria M1-M7 (WORKLOG, session 2026-10-25), applied literally to code/results/lm/lm2{e,s}_w*.jsonl.
Usage: .venv-lm/bin/python code/lm/analyze_lm2.py [> code/results/lm/lm2_analysis.txt]
Delta = COVER-arm - comparator, paired by seed, nats/token, lower is better. A diverged run counts as a loss for its
arm: its paired difference is +inf (candidate) or -inf (comparator), which fails any mean criterion it enters.
Descriptive extras: median, two-sided paired t p, seed-bootstrap 95 % interval (finite pairs only).
"""
import os
import sys
import numpy as np
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze_lm                                       # noqa: E402

SEEDS = list(range(70, 80))
BIG = 1e6                                               # stands in for an infinite difference in the rank test


def table(tag):
    out = {}
    for r in analyze_lm.load([tag]):
        out[(r["world"], r["arm"], r["seed"])] = r
    return out


def xent(r, key):
    return r[key] if r.get("ok", True) else np.inf


def paired(by, world, a, b, key="xent"):
    d = []
    for s in SEEDS:
        ra, rb = by.get((world, a, s)), by.get((world, b, s))
        if ra is None or rb is None:
            continue
        xa, xb = xent(ra, key), xent(rb, key)
        d.append(0.0 if np.isinf(xa) and np.isinf(xb) else xa - xb)
    return np.array(d)


def describe(d):
    if not len(d):
        return "n=0 (no runs yet)"
    fin = d[np.isfinite(d)]
    wins = int((d < 0).sum())
    s = f"n={len(d)} mean {d.mean():+.4f} median {np.median(d):+.4f} wins {wins}/{len(d)}"
    if len(fin) > 2 and fin.std() > 0:
        rng = np.random.default_rng(20261025)
        boot = fin[rng.integers(0, len(fin), (20000, len(fin)))].mean(1)
        s += (f"  t p {stats.ttest_1samp(fin, 0).pvalue:.3g}"
              f"  boot95 [{np.percentile(boot, 2.5):+.4f}, {np.percentile(boot, 97.5):+.4f}]")
    if not np.all(np.isfinite(d)):
        s += f"  ({int((~np.isfinite(d)).sum())} diverged pair(s))"
    return s


def wilcoxon_less(d):
    dd = np.where(np.isfinite(d), d, np.sign(d) * BIG)
    return stats.wilcoxon(dd, alternative="less").pvalue if np.any(dd != 0) else 1.0


def mean_wins(d, need=8):
    return len(d) == len(SEEDS) and d.mean() < 0 and int((d < 0).sum()) >= need


def blowups(by, arm, worlds=("X", "H", "S1")):
    """Pre-registered: any recorded evaluation with F_pi above that seed's pretrained F_pi (or a diverged run)."""
    bad, n = [], 0
    for w in worlds:
        for s in SEEDS:
            r = by.get((w, arm, s))
            if r is None:
                continue
            n += 1
            if not r.get("ok", True) or any(np.mean(c) > np.mean(r["base_pc"]) for _, c in r["hist"]):
                bad.append((w, s))
    return bad, n


def complete(tab, world, arms):
    return all((world, a, s) in tab for a in arms for s in SEEDS)


def main():
    e, sk, eL = table("lm2e"), table("lm2s"), table("lm2eL")
    C, FC, F0 = "COVER-clip", "FedNova-clip", "FedNova"
    res = {}
    print("LM2 — pre-registered criteria (seeds 70-79)\n")
    # Precedence fixed in WORKLOG (contingency, 18:50): a world's runs come from lm2e (as queued) when complete there,
    # otherwise from the laptop contingency lm2eL; never mixed within a world.
    for w in ("X", "H", "S1"):
        if not complete(e, w, (C, FC, F0)) and any(k[0] == w for k in eL):
            e = {k: v for k, v in e.items() if k[0] != w}
            e.update({k: v for k, v in eL.items() if k[0] == w and k[1] in (C, FC, F0)})
            print(f"world {w}: laptop contingency runs (lm2eL)")
    ck = e if complete(e, "X", ("COVER-ckpt-clip",)) else eL
    if ck is eL and eL:
        print("M6: laptop contingency runs (lm2eL), with their own FedNova-clip comparator")
    for w in ("X", "H", "S1"):
        hp = {a: e[(w, a, SEEDS[0])]["hp"] for a in (C, FC, F0) if (w, a, SEEDS[0]) in e}
        print(f"tuned (eta_s, beta) {w}: {hp}")

    d = paired(e, "X", C, FC)
    res["M1"] = len(d) == len(SEEDS) and mean_wins(d) and wilcoxon_less(d) < 0.05
    print(f"\nM1 X F_pi {C} - {FC}: {describe(d)}  Wilcoxon1 p {wilcoxon_less(d) if len(d) else float('nan'):.3g}"
          f"  -> {'MET' if res['M1'] else 'NOT MET'}")
    d = paired(e, "X", C, F0)
    res["M2"] = mean_wins(d)
    print(f"M2 X F_pi {C} - {F0}: {describe(d)}  -> {'MET' if res['M2'] else 'NOT MET'}")
    d = paired(e, "X", C, FC, "weak")
    res["M3"] = mean_wins(d)
    print(f"M3 X weak CE {C} - {FC}: {describe(d)}  -> {'MET' if res['M3'] else 'NOT MET'}")
    ok4 = []
    for w in ("S1", "H"):
        for b in (FC, F0):
            d = paired(e, w, C, b)
            ok = len(d) == len(SEEDS) and d.mean() <= 0.005
            ok4.append(ok)
            print(f"M4 {w} F_pi {C} - {b}: {describe(d)}  -> {'ok' if ok else 'FAIL'} (bar <= +0.005)")
    res["M4"] = len(ok4) == 4 and all(ok4)
    print(f"M4 -> {'MET' if res['M4'] else 'NOT MET'}")
    bad, n = blowups(e, C)
    res["M5"] = n == 3 * len(SEEDS) and not bad
    print(f"M5 blow-ups in {n} {C} eval runs: {bad or 'none'}  -> {'MET' if res['M5'] else 'NOT MET'}")
    for arm in (FC, F0):
        b2, n2 = blowups(e, arm)
        print(f"   (descriptive) blow-ups in {n2} {arm} runs: {b2 or 'none'}")

    if all(res[k] for k in ("M1", "M2", "M3", "M4", "M5")):
        verdict = "WIN"
    elif all(res[k] for k in ("M1", "M2", "M3")):
        verdict = "WIN in X only (M4 or M5 not met)"
    else:
        verdict = "NOT A WIN (" + ", ".join(k for k in ("M1", "M2", "M3") if not res[k]) + " not met)"
    print(f"\nVERDICT: {verdict}")

    print("\nsecondary")
    d = paired(ck, "X", "COVER-ckpt-clip", FC)
    print(f"M6 X F_pi COVER-ckpt-clip - {FC}: {describe(d)}  -> {'MET' if mean_wins(d) else 'NOT MET'}")
    d = paired(sk, "X", C, FC)
    print(f"M7 X F_pi {C} - {FC}, reach sketch: {describe(d)}  -> {'MET' if mean_wins(d) else 'NOT MET'}")

    # Use the same registered threshold for secondary arms. Recovery does not erase a crossing.
    for label, tab, arm in (("checkpointed", ck, "COVER-ckpt-clip"), ("reach sketch", sk, C)):
        bad_secondary, n_secondary = blowups(tab, arm, worlds=("X",))
        print(f"   (descriptive) {label} blow-ups in {n_secondary} runs: {bad_secondary or 'none'}")

    print("\ndescriptive: worst-client CE and per-world tables")
    for w in ("X", "H", "S1"):
        for b in (FC, F0):
            d = paired(e, w, C, b, "worst")
            if len(d):
                print(f"  {w} worst CE {C} - {b}: {describe(d)}")
    print("\n--- analyze_lm tables, reference FedNova-clip (lm2e) ---")
    analyze_lm.main(["lm2e"], FC)
    if eL:
        print("\n--- laptop contingency runs (lm2eL) ---")
        analyze_lm.main(["lm2eL"], FC)
    if sk:
        print("\n--- reach-sketch ablation (lm2s) ---")
        analyze_lm.main(["lm2s"], FC)


if __name__ == "__main__":
    main()
