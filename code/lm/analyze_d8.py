"""analyze_d8.py - applies the rules of research/d8/2026-12-12_alike/prereg_nr_gpt2.md as written. Written before any D8 GPT-2 row.
usage: python code/lm/analyze_d8.py [d8_dir]     (default code/results/lm/d8: d8p_* d8q_* probe rows, d8f_* d8r_* run rows)
Also reads LM11 rows (code/results/lm/lm11, Kaggle T4 fp16, X/QX seeds 238-257) and LM9 rows (research/d1/lm9_res, d1 bf16,
seeds 170-189) for the composed legs. Writes <d8_dir>/../d8_analysis.txt.
NR row of a seed = the SAFE2 row if the probe gate opened (R > 1.0), else the FedAvg-n row (d8_run.py: the probe is a separate
pre-training step on its own RNG stream; re-execution check d8r)."""
import glob
import json
import os
import sys
import numpy as np
from scipy.stats import wilcoxon, t as tdist

HERE = os.path.dirname(os.path.abspath(__file__))
D8 = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "results", "lm", "d8")
LM11 = os.path.join(HERE, "..", "results", "lm", "lm11")
LM9 = os.path.join(HERE, "..", "..", "research", "d1", "lm9_res")
SAFE2, NOVA, NAIVE = "COVER-rtr2-r0-clip", "FedNova-clip", "FedAvg-n"
KAPPA_G = 1.0
FRESH = range(301, 317)
FAIL = 10.0
out = []


def p(s=""):
    print(s)
    out.append(s)


def load(paths, keep=lambda r: True):
    rows = []
    for f in paths:
        rows += [json.loads(l) for l in open(f) if l.strip()]
    return [r for r in rows if keep(r)]


def F(r):
    x = r.get("xent")
    return FAIL if (x is None or not np.isfinite(x) or r.get("ok") is False) else float(x)


def wil(d):
    d = np.asarray(d, float)
    if len(d) == 0:
        return None
    pv = wilcoxon(d, alternative="less", method="exact").pvalue if np.any(d != 0) else 1.0
    hw = float(tdist.ppf(.975, len(d) - 1) * d.std(ddof=1) / len(d) ** .5) if len(d) > 1 else np.nan
    return dict(n=len(d), mean=float(d.mean()), med=float(np.median(d)), wins=int((d < 0).sum()), p=float(pv),
                ci=(float(d.mean()) - hw, float(d.mean()) + hw))


def fmt(t):
    if t is None:
        return "missing"
    return (f"n={t['n']:2d} mean {t['mean']:+.4f} median {t['med']:+.4f} wins {t['wins']}/{t['n']} "
            f"p(one-sided exact Wilcoxon, <0) {t['p']:.2e} 95%CI [{t['ci'][0]:+.4f}, {t['ci'][1]:+.4f}]")


def index(rows):
    I = {}
    for r in rows:
        I[(r["world"], r["arm"], r["seed"])] = r
    return I


def nr_row(I, gate, w, s, pp=""):
    a = SAFE2 if gate == SAFE2 else NAIVE
    return I.get((w, a + pp, s))


def paired(I, G, w, seeds, other, pp=""):
    """d_s = F(NR) - F(other); NR composed from the gate G[(w, s)]"""
    d = []
    for s in seeds:
        if (w, s) not in G:
            continue
        a, b = nr_row(I, G[(w, s)], w, s, pp), I.get((w, other + pp, s))
        if a is not None and b is not None:
            d.append(F(a) - F(b))
    return d


def main():
    probes = load(glob.glob(os.path.join(D8, "d8[pq]_w*.jsonl")), lambda r: r["arm"] == "PROBE")
    G, RV = {}, {}
    for r in probes:
        G[(r["world"], r["seed"])] = r["gate"]
        RV[(r["world"], r["seed"])] = (r["R"], r["G"])
        assert (r["R"] > KAPPA_G) == (r["gate"] == SAFE2)
    p(f"D8 COVER+NR analysis (prereg_nr_gpt2.md). gate: R > {KAPPA_G} -> {SAFE2}, else {NAIVE}. {len(probes)} probe rows.")
    p("\n== Probe statistic R (and secondary G) per world and seed block")
    blocks = [("fresh 301-316", FRESH), ("dev 60-69,100-101", list(range(60, 70)) + [100, 101]), ("LM9 170-189", range(170, 190)),
              ("LM11 238-257", range(238, 258))]
    for name, ss in blocks:
        for w in ("X", "QX", "H", "Q", "S1"):
            v = [RV[(w, s)] for s in ss if (w, s) in RV]
            if not v:
                continue
            R_ = np.array([x[0] for x in v]); G_ = np.array([x[1] for x in v])
            nopen = int((R_ > KAPPA_G).sum())
            p(f"  {name:18s} {w:3s} n={len(v):2d} R min {R_.min():.3f} median {np.median(R_):.3f} max {R_.max():.3f} | "
              f"G median {np.median(G_):.3f} | open {nopen}/{len(v)}")
    # ---------------- P0: gate decisions on the fresh seeds
    p("\n== P0 [primary] gate decisions, fresh seeds 301-316: X and QX open on >= 15/16, H and S1 closed on >= 15/16")
    p0 = True
    for w, want in (("X", SAFE2), ("QX", SAFE2), ("H", NAIVE), ("S1", NAIVE)):
        dec = [G[(w, s)] for s in FRESH if (w, s) in G]
        ok = len(dec) == 16 and sum(d == want for d in dec) >= 15
        p0 &= ok
        p(f"  {w:3s}: {sum(d == want for d in dec)}/{len(dec)} as wanted ({want}) -> {'PASS' if ok else 'FAIL'}")
    dq = [G[("Q", s)] for s in FRESH if ("Q", s) in G]
    p(f"  [descriptive] Q (rho .5, data-rich client 0; COVER lost +0.009 in LM10): closed {sum(d == NAIVE for d in dq)}/{len(dq)}")
    # ---------------- P1: alike-world cost, fresh seeds, plain F
    runs = load(glob.glob(os.path.join(D8, "d8f_w*.jsonl")))
    I = index(runs)
    p("\n== P1 [primary] alike-world cost, fresh seeds 301-316, plain F at T = 40: d = F(NR) - F(FedAvg-n); "
      "PASS iff mean <= +0.008 and 95% CI upper end < +0.015 (H and S1 separately)")
    p1 = True
    for w in ("H", "S1"):
        t = wil(paired(I, G, w, FRESH, NAIVE))
        ok = t is not None and t["n"] >= 10 and t["mean"] <= 0.008 and t["ci"][1] < 0.015
        p1 &= ok
        p(f"  P1-{w}: {fmt(t)} -> {'PASS' if ok else 'FAIL'}")
    p("\n== P2 [primary] the removed cost is real: SAFE2 - FedAvg-n on the same fresh seeds, plain F, mean > +0.008 "
      "(else the H/S1 test had no cost to remove) - reported per world")
    p2 = {}
    for w in ("H", "S1"):
        d = [F(I[(w, SAFE2, s)]) - F(I[(w, NAIVE, s)]) for s in FRESH if (w, SAFE2, s) in I and (w, NAIVE, s) in I]
        t = wil(d)
        p2[w] = t is not None and t["mean"] > 0.008
        p(f"  P2-{w}: SAFE2 - FedAvg-n {fmt(t)} -> {'cost present' if p2[w] else 'NO COST to remove'}")
        h = wil(paired(I, G, w, FRESH, NAIVE))
        if t is not None and h is not None and t["mean"] > 0:
            p(f"         NR cost / SAFE2 cost = {h['mean'] / t['mean']:+.3f} (H1 of the brief: <= 0.5)")
    p("\n== Secondary (no claim on failure)")
    for w in ("H", "S1"):
        for pp in ("", "+PP2"):
            p(f"  [{w}{pp}] NR - FedAvg-n: {fmt(wil(paired(I, G, w, FRESH, NAIVE, pp)))}")
            p(f"  [{w}{pp}] NR - FedNova-clip: {fmt(wil(paired(I, G, w, FRESH, NOVA, pp)))}")
            p(f"  [{w}{pp}] NR - SAFE2: {fmt(wil(paired(I, G, w, FRESH, SAFE2, pp)))}")
            d = [F(I[(w, SAFE2 + pp, s)]) - F(I[(w, NOVA + pp, s)]) for s in FRESH if (w, SAFE2 + pp, s) in I and (w, NOVA + pp, s) in I]
            p(f"  [{w}{pp}] SAFE2 - FedNova-clip: {fmt(wil(d))}")
    # ---------------- P3: retained advantage, composed with LM11 (same Kaggle T4 fp16 code path)
    l11 = load(glob.glob(os.path.join(LM11, "lm11_w*.jsonl")))
    J = index(l11)
    p("\n== P3 [primary] retained heterogeneous-world advantage, LM11 seeds 238-257 (X, QX), NR composed from LM11 rows: "
      "PASS iff mean of F(NR) - F(SAFE2) <= +0.01 for plain AND PP2 in X and in QX")
    p3 = True
    for w in ("X", "QX"):
        for pp in ("", "+PP2"):
            t = wil(paired(J, G, w, range(238, 258), SAFE2, pp))
            ok = t is not None and t["n"] >= 10 and t["mean"] <= 0.01
            p3 &= ok
            p(f"  P3-{w}{pp}: NR - SAFE2 {fmt(t)} -> {'PASS' if ok else 'FAIL'}")
            p(f"     [secondary] NR - FedNova-clip {fmt(wil(paired(J, G, w, range(238, 258), NOVA, pp)))}")
            p(f"     [secondary] NR - FedAvg-n {fmt(wil(paired(J, G, w, range(238, 258), NAIVE, pp)))}")
    # ---------------- secondary: LM9 composed replicate (d1 bf16 rows; probe on T4 fp16)
    l9 = load([os.path.join(LM9, f) for f in ("lm9_wd0.jsonl", "lm9_wk00.jsonl", "lm9_wk10.jsonl") if os.path.exists(os.path.join(LM9, f))])
    K9 = index(l9)
    p("\n== Secondary: LM9 seeds 170-189 composed replicate (rows on d1 bf16, probe on T4 fp16: decisions only)")
    for w in ("H", "S1", "X"):
        for pp in ("", "+PP2"):
            p(f"  [{w}{pp}] NR - FedAvg-n {fmt(wil(paired(K9, G, w, range(170, 190), NAIVE, pp)))}")
            p(f"  [{w}{pp}] NR - FedNova-clip {fmt(wil(paired(K9, G, w, range(170, 190), NOVA, pp)))}")
            p(f"  [{w}{pp}] NR - SAFE2 {fmt(wil(paired(K9, G, w, range(170, 190), SAFE2, pp)))}")
    # ---------------- re-execution check
    rr = load(glob.glob(os.path.join(D8, "d8r_w*.jsonl")))
    p("\n== Re-execution check (same seed, separate process): d8r vs d8f")
    for r in rr:
        b = I.get((r["world"], r["arm"], r["seed"]))
        p(f"  {r['world']} {r['arm']} {r['seed']}: |dF| = {abs(F(r) - F(b)) if b else float('nan'):.2e} (bitwise {b is not None and r.get('pc') == b.get('pc')})")
    p(f"\nPRIMARY: P0 {'PASS' if p0 else 'FAIL'}, P1 {'PASS' if p1 else 'FAIL'}, P3 {'PASS' if p3 else 'FAIL'}; "
      f"P2 cost present: {p2}")
    p("VERDICT: " + ("ALL PRIMARY RULES PASS" if (p0 and p1 and p3) else "NOT ALL PRIMARY RULES PASS (reported as written)"))
    open(os.path.join(D8, "..", "d8_analysis.txt"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
