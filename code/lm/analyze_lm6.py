"""Applies the preregistered rules of prereg_lm6.md literally.   Usage:
    .venv-lm/bin/python code/lm/analyze_lm6.py > code/results/lm/lm6_analysis.txt
Part A: engine statistical check, lmf_check_wf0.jsonl (engine, seeds 80-99, X, T=40) vs recorded LM3 lm3_wd0.jsonl: E1-E3.
Part B: LM6, lm6_wd0.jsonl (T=120): X seeds 110-121, H seeds 110-117: M1-M5.   Part C: exploratory separability summary.
Delta = COVER-clip - FedNova-clip, F_pi = row["xent"] (mean of last 4 evals); weak = row["weak"] (clients 3, 4).
A diverged (non-finite) COVER-clip run counts as a loss (Delta=+inf, rank stand-in BIG); a diverged FedNova-clip run as a win.
"""
import json
import os
import numpy as np
from scipy import stats

RES = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "lm"))
A, B = "COVER-clip", "FedNova-clip"
BIG = 1e6


def rows_of(fname):
    out = {}
    for line in open(os.path.join(RES, fname)):
        r = json.loads(line)
        out.setdefault((r["world"], r["arm"], r["seed"]), r)  # duplicates: keep first
    return out


def x(r, key="xent"):
    return r[key] if r.get("ok", True) and np.isfinite(r.get(key, np.inf)) else np.inf


def deltas(rows, world, seeds, key="xent"):
    d = {}
    for sd in seeds:
        ra, rb = rows.get((world, A, sd)), rows.get((world, B, sd))
        if ra is None or rb is None:
            continue
        xa, xb = x(ra, key), x(rb, key)
        d[sd] = 0.0 if np.isinf(xa) and np.isinf(xb) else xa - xb
    return np.array([d[s] for s in sorted(d)])


def boot(fin, n=20000):
    rng = np.random.default_rng(20261126)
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


def blowups(rows, world, seeds):
    nf, n = [], 0
    for sd in seeds:
        r = rows.get((world, A, sd))
        if r is None:
            continue
        n += 1
        if not r.get("ok", True) or not np.isfinite(r.get("xent", np.inf)):
            nf.append(sd)
    return nf, n


def part_a():
    print("=" * 100 + "\nPART A  engine statistical check (fedlora_fast via run_fast.py) vs recorded LM3 (fedlora.py), X, T=40, seeds 80-99")
    eng, ref = rows_of("lmf_check_wf0.jsonl"), rows_of("lm3_wd0.jsonl")
    seeds = list(range(80, 100))
    e1 = e2 = True
    for arm in (A, B):
        d = []
        for sd in seeds:
            re_, rr = eng.get(("X", arm, sd)), ref.get(("X", arm, sd))
            if re_ is None or rr is None:
                continue
            d.append(x(re_) - x(rr))
        d = np.array(d)
        n = len(d)
        if n < 2:
            print(f"  {arm}: n={n} INCOMPLETE")
            e1 = e2 = False
            continue
        m, sd_ = d.mean(), d.std(ddof=1)
        hw = stats.t.ppf(0.975, n - 1) * sd_ / np.sqrt(n)
        ok1, ok2 = abs(m) <= 0.010, hw <= 0.020
        e1 &= ok1
        e2 &= ok2
        print(f"  {arm:13s} n={n} mean d {m:+.4f}  t95 half-width {hw:.4f}  (sd {sd_:.4f}) | E1 |mean|<=0.010 "
              f"{'PASS' if ok1 else 'FAIL'} | E2 hw<=0.020 {'PASS' if ok2 else 'FAIL'}")
    de = deltas(eng, "X", seeds)
    dr = deltas(ref, "X", seeds)
    e3 = len(de) > 0 and de.mean() <= -0.100
    print(f"  engine paired X effect (COVER-clip - FedNova-clip): {describe(de)}  | LM3 reference same seeds: {describe(dr)}")
    print(f"  E3 engine effect <= -0.100: mean {de.mean():+.4f} -> {'PASS' if e3 else 'FAIL'}")
    if e1 and e2 and e3:
        v = "PASS"
    elif not e2:
        v = "INCONCLUSIVE (E2 not met)"
    else:
        v = "FAIL"
    print(f"  PART A VERDICT: {v}   [E1 {e1}, E2 {e2}, E3 {e3}]")
    secs = [r["secs"] for r in eng.values()]
    rs = [r["secs"] for r in ref.values()]
    print(f"  per-run seconds: engine mean {np.mean(secs):.0f}s (LM3 reference runs {np.mean(rs):.0f}s). "
          f"Peak VRAM is not stored in the rows; queue log reports peak ~3.2 GB at R=2 (see queue_d1_24h.log).")


def part_b():
    print("=" * 100 + "\nPART B  LM6, T=120 (frozen fedlora.py), COVER-clip vs FedNova-clip  (prereg_lm6.md M1-M5)")
    rows = rows_of("lm6_wd0.jsonl")
    res = {}
    for world, seeds, nmin in (("X", range(110, 122), 8), ("H", range(110, 118), 6)):
        d = deltas(rows, world, seeds)
        res[world] = d
        print(f"  world {world}: F_pi {describe(d)}  (required n >= {nmin}: {'ok' if len(d) >= nmin else 'INCOMPLETE'})")
        print(f"    secs/run mean {np.mean([r['secs'] for (w, _, _), r in rows.items() if w == world]):.0f}")
    dx, dh = res["X"], res["H"]
    ok = {}
    if len(dx) >= 8:
        p1 = wil(dx, "less")
        ok["M1"] = dx.mean() < 0 and (dx < 0).mean() >= 0.75 and p1 < 0.05
        print(f"  M1 (X: mean<0, >=75% better, one-sided Wilcoxon p<.05): mean {dx.mean():+.4f}, better {int((dx<0).sum())}/{len(dx)} "
              f"({(dx<0).mean():.0%}), p {p1:.3g} -> {'PASS' if ok['M1'] else 'FAIL'}")
        dw = deltas(rows, "X", range(110, 122), key="weak")
        p2 = wil(dw, "less")
        ok["M2"] = dw.mean() < 0 and p2 < 0.05
        print(f"  M2 (X weak clients 3,4): {describe(dw)} one-sided p {p2:.3g} -> {'PASS' if ok['M2'] else 'FAIL'}")
        ok["M3"] = dx.mean() <= -0.0725
        print(f"  M3 (X persistence, mean <= -0.0725): mean {dx.mean():+.4f} -> {'PASS' if ok['M3'] else 'FAIL'}")
    else:
        print("  X incomplete: M1-M3 no verdict")
    if len(dh) >= 6:
        ok["M4"] = dh.mean() <= 0.0255
        print(f"  M4 (H regret does not grow, mean Delta_H <= +0.0255): mean {dh.mean():+.4f} -> {'PASS' if ok['M4'] else 'FAIL'}")
        print(f"     also reported N1-style (mean Delta_H <= +0.005): {'PASS' if dh.mean() <= 0.005 else 'FAIL'}; "
              f"two-sided Wilcoxon p {wil(dh, 'two-sided'):.3g}; one-sided (COVER worse) p {wil(dh, 'greater'):.3g}")
    else:
        print("  H incomplete: M4 no verdict")
    bx, nx = blowups(rows, "X", range(110, 122))
    bh, nh = blowups(rows, "H", range(110, 118))
    ok["M5"] = len(bx) <= 1 and len(bh) <= 1
    print(f"  M5 COVER-clip non-finite runs: X {len(bx)}/{nx} {bx}, H {len(bh)}/{nh} {bh} -> {'PASS' if ok['M5'] else 'FAIL'}")
    print(f"  PART B summary: " + ", ".join(f"{k} {'PASS' if v else 'FAIL'}" for k, v in ok.items()))
    print("  (no rule) worst-client CE Delta:",
          *[f"{w}: {describe(deltas(rows, w, range(110, 122), key='worst'))}" for w in ("X", "H")], sep="\n    ")
    print("  (no rule) weak-client CE Delta H:", describe(deltas(rows, "H", range(110, 118), key="weak")))
    # per-client CE deltas
    for w, seeds in (("X", range(110, 122)), ("H", range(110, 118))):
        pcd = []
        for sd in seeds:
            ra, rb = rows.get((w, A, sd)), rows.get((w, B, sd))
            if ra and rb:
                pcd.append(np.array(ra["pc"]) - np.array(rb["pc"]))
        if pcd:
            print(f"  (no rule) per-client CE Delta mean, world {w}: " + " ".join(f"{v:+.3f}" for v in np.mean(pcd, 0)))
    print("  (no rule) T=40 reference for H: +0.0255 (LM4-H), X: -0.145 (LM3)")


def part_c():
    print("=" * 100 + "\nPART C  D2 separability extension (EXPLORATORY, no rule)")
    rows = {}
    for line in open(os.path.join(RES, "separability.jsonl")):
        r = json.loads(line)
        rows[(r["world"], r["seed"], r["at"])] = r
    groups = {}
    for (w, sd, at), r in rows.items():
        kind = "start" if at == "start" else ("COVER" if "_COVER_" in at else "FedNova" if "_FedNova_" in at else at)
        groups.setdefault((w, kind), []).append((r["within"]["cv"]["err_sig"], r["new"]["cv"]["err_sig"], sd))
    for k in sorted(groups):
        g = np.array([(a, b) for a, b, _ in groups[k]])
        print(f"  {k[0]} {k[1]:8s} n={len(g)} noise-corrected CV error  within {g[:,0].mean():.3f}  new {g[:,1].mean():.3f}"
              f"  (within < new in {int((g[:,0] < g[:,1]).sum())}/{len(g)})")


if __name__ == "__main__":
    part_a()
    part_b()
    part_c()
