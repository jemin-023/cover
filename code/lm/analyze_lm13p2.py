"""analyze_lm13p2.py - applies prereg_lm13_p2.md as written (LM13-P2: FedProx, FedAdam, MIFA, trimmed mean vs COVER on GPT-2). Written before any row exists.
usage: .venv-lm/bin/python code/lm/analyze_lm13p2.py [results_dir]
  default results_dir code/results/lm/lm13p2:  lm13p2t_w*.jsonl (tuning, seeds 236-237, X), lm13p2f_w*.jsonl (final), lm13p2_selection.json (the kernel's selection)
  COVER rows: ../lm11/lm11_w*.jsonl (arm COVER-rtr2-r0-clip, lr0 0.2, seeds 238-257);  tuned FedAvg-n (context): ../lm12/lm12t_w*.jsonl (arm FedAvg-n, lr0 0.02)
Prints "no rows" and exits 0 when there is nothing to analyse; otherwise also writes <results_dir>/../lm13p2_analysis.txt.
The grid below is a copy of lm13_run.GRID (lm13_run imports torch, this script does not); `python code/lm/lm13_run.py grid` prints the original."""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze_lm10 as A  # noqa: E402

RES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "results", "lm", "lm13p2")
RES11, RES12 = os.path.join(RES, "..", "lm11"), os.path.join(RES, "..", "lm12")
COVER, NAIVE = "COVER-rtr2-r0-clip", "FedAvg-n"
TUNE_SEEDS = (236, 237)
S_X = range(238, 258)                  # n = 20, paired with LM11 COVER rows
S_QX = range(238, 243)                 # n = 5, descriptive
BASE_LR0 = 0.02
D2_MARGIN = 0.08
FAMILIES = ("FedProx", "FedAdam", "MIFA", "TrimMean")
GRID = ([("FedProx", f"FedProx-mu{mu:g}", (1.0, 0.0)) for mu in (0.01, 0.1)]
        + [("FedAdam", f"FedAdam-tau{tau:g}", (eta, 0.9)) for tau in (0.001, 0.01) for eta in (0.01, 0.03, 0.1)]
        + [("MIFA", "MIFA", (es, 0.0)) for es in (0.3, 1.0)]
        + [("TrimMean", "TrimMean", (es, 0.0)) for es in (1.0, 3.1623)])
out = []


def p(s=""):
    print(s)
    out.append(s)


def order_key(fam, arm, hp):
    """tie-break of the selection rule: smaller mu; smaller eta, then smaller tau; smaller eta_s."""
    if fam == "FedProx":
        return (float(arm[len("FedProx-mu"):]),)
    if fam == "FedAdam":
        return (hp[0], float(arm[len("FedAdam-tau"):]))
    return (hp[0],)


def rows_of(pattern, res):
    R = []
    for f in sorted(glob.glob(os.path.join(res, pattern))):
        R += [json.loads(line) for line in open(f)]
    return R


def lr_ok(r, lr0):
    return r.get("lr0") is None or abs(r["lr0"] - lr0) < 1e-9          # failed rows carry no lr0 field


tune = [r for r in rows_of("lm13p2t_w*.jsonl", RES) if not r["arm"].endswith("+PP2")]
final_all = rows_of("lm13p2f_w*.jsonl", RES)
if not tune and not final_all:
    print("no rows")
    sys.exit(0)

p("LM13-P2 analysis (prereg_lm13_p2.md). F = plain-deploy xent at T = 40, lower is better; COVER = COVER-rtr2-r0-clip (LM11 rows, lr0 0.2, server (1.0, 0.5)).")
p(f"baselines run at local lr0 {BASE_LR0}, FedAvg-n local training and reporting; small tuning grids (12 configs, 2 seeds, world X): "
  "'COVER vs baselines tuned on a small grid', not 'COVER vs the best possible FedProx / FedAdam / MIFA / trimmed mean'.")

# ================================================================ tuning stage
p(f"\n== tuning (seeds {TUNE_SEEDS[0]}-{TUNE_SEEDS[1]}, world X): mean plain F over the two seeds, non-finite = 10")
sel, complete = {}, True
for fam, arm, hp in GRID:
    v = [A.F(r) for r in tune if r["world"] == "X" and r["arm"] == arm and tuple(r["hp"]) == tuple(hp) and r["seed"] in TUNE_SEEDS and lr_ok(r, BASE_LR0)]
    m = float(np.mean(v)) if len(v) == len(TUNE_SEEDS) else None
    complete &= m is not None
    p(f"  {fam:9s} {arm:18s} hp {hp}  n={len(v)}  mean F " + (f"{m:.4f}" if m is not None else "missing"))
    key = (m if m is not None else 99.0,) + order_key(fam, arm, hp)
    if fam not in sel or key < sel[fam][0]:
        sel[fam] = (key, dict(arm=arm, hp=hp, F=key[0]))
sel = {f: s[1] for f, s in sel.items()}
for fam in FAMILIES:
    s = sel.get(fam)
    edge = ""
    if s and s["F"] < 99.0:
        if fam == "FedAdam":                                     # eta has 3 grid points: an interior pick exists
            etas = sorted({h[0] for f_, a_, h in GRID if f_ == fam})
            if s["hp"][0] in (etas[0], etas[-1]):
                edge = f"  [eta {s['hp'][0]:g} is at the edge of the 3-point eta grid {etas}: optimum not established]"
        else:
            edge = "  [2-point grid: the optimum cannot be located inside it, only compared between the two points]"
    p(f"  -> {fam}: selected {s['arm']} hp {s['hp']} F {s['F']:.4f}{edge}" if s else f"  -> {fam}: none")
sf = os.path.join(RES, "lm13p2_selection.json")
if os.path.exists(sf):
    ks = json.load(open(sf))["selection"]
    agree = all(f in ks and ks[f]["arm"] == sel[f]["arm"] and tuple(ks[f]["hp"]) == tuple(sel[f]["hp"]) for f in sel)
    p(f"  kernel's own selection: {ks}  (agrees with this script: {agree})")
if not complete:
    p("  tuning grid incomplete: the final stage is not analysed")

# ================================================================ final stage
R11 = {}
for r in rows_of("lm11_w*.jsonl", RES11):
    if r["arm"].startswith(COVER) and lr_ok(r, 0.2) and r["seed"] in S_X:
        R11[(r["world"], r["arm"], r["seed"])] = r
R12 = {}
for r in rows_of("lm12t_w*.jsonl", RES12):
    if r["arm"] == NAIVE and lr_ok(r, BASE_LR0) and r["seed"] in S_X:
        R12[(r["world"], r["arm"], r["seed"])] = r
RF = {}
for r in final_all:
    RF[(r["world"], r["arm"], r["seed"], tuple(r["hp"]))] = r


def frow(w, fam, s, pp=False):
    return RF.get((w, sel[fam]["arm"] + ("+PP2" if pp else ""), s, tuple(sel[fam]["hp"])))


def crow(w, s, pp=False):
    return R11.get((w, COVER + ("+PP2" if pp else ""), s))


def drows(w, fam, seeds, pp=False):
    d = []
    for s in seeds:
        a, b = crow(w, s, pp), frow(w, fam, s, pp)
        if a is not None and b is not None:
            d.append(A.F(a) - A.F(b))
    return d


if complete and final_all:
    p("\n== primary rules (X, seeds 238-257, n = 20): d = F(COVER) - F(baseline at its X-selected config) < 0, one-sided exact Wilcoxon, Holm over the 4 baselines, alpha .05; "
      "a baseline run that is non-finite counts as F = 10; an incomplete pair set (n < 20) counts as FAIL")
    tests = {f: A.wil(drows("X", f, S_X)) for f in FAMILIES}
    live = {f: t for f, t in tests.items() if t is not None}
    adj = A.holm({f: t["p"] for f, t in live.items()}) if live else {}
    n_pass = 0
    for i, f in enumerate(FAMILIES, 1):
        t = tests[f]
        if t is None:
            p(f"  P{i} [X: COVER vs {f}] missing")
            continue
        ok = t["n"] == 20 and adj[f] < 0.05 and t["mean"] < 0
        n_pass += ok
        rev = A.wil([-x for x in drows("X", f, S_X)])
        p(f"  P{i} [X: COVER vs {f} {sel[f]['arm']} {sel[f]['hp']}] {A.fmt(t, adj[f])} -> {A.pf(ok)}" + ("" if t["n"] == 20 else f"  (n = {t['n']}: FAIL)"))
        p(f"      reverse direction (baseline better than COVER, descriptive): p = {rev['p']:.2e}")
    p(f"  summary: COVER beats {n_pass} of 4 tuned baselines in X at Holm-adjusted alpha .05 (family of 4).")

    # ---------------------------------------------------------------- secondary
    p("\n== secondary (no claim on failure)")
    p("  QX (seeds 238-242, n = 5, DESCRIPTIVE: the smallest attainable one-sided p is 1/32 = .031, so no Holm-significant claim is possible): d = F(COVER) - F(baseline)")
    for f in FAMILIES:
        d = drows("QX", f, S_QX)
        t = A.wil(d)
        p(f"  QX  {f:9s}: " + (A.fmt(t) + f"  per-seed d {[round(x, 3) for x in d]}" if t else "no rows"))
    p("  PP2 deployment (X, n = 20): d = F(COVER+PP2) - F(baseline+PP2), same hp; descriptive")
    for f in FAMILIES:
        t = A.wil(drows("X", f, S_X, pp=True))
        p(f"  X   {f:9s}+PP2: " + (A.fmt(t) if t else "no rows"))
    p("  baseline vs tuned FedAvg-n (LM12 rows lm12t, lr0 0.02): e = F(baseline) - F(FedAvg-n tuned) < 0 means the baseline improves on a tuned FedAvg-n")
    for w, seeds in (("X", S_X), ("QX", S_QX)):
        for f in FAMILIES:
            e = [A.F(frow(w, f, s)) - A.F(R12[(w, NAIVE, s)]) for s in seeds if frow(w, f, s) is not None and (w, NAIVE, s) in R12]
            t = A.wil(e)
            p(f"  {w:2s}  {f:9s} - FedAvg-n tuned: " + (A.fmt(t) if t else "no rows (lm12t missing for this world/seed)"))
    p("  worst-client CE (mean over seeds), D1 blow-ups (a test-CE mark above the base model; F counted 10 if non-finite), D2 (F > arm median + 0.08), X")
    cr = [crow("X", s) for s in S_X if crow("X", s)]
    if cr:
        p(f"  COVER      : worst-client CE {np.mean([r['worst'] for r in cr]):.4f}; median F {np.median([A.F(r) for r in cr]):.4f}; D1 {sum(A.blowup(r) for r in cr)}")
    for f in FAMILIES:
        rs = [frow("X", f, s) for s in S_X if frow("X", f, s)]
        if not rs:
            continue
        Fs = np.array([A.F(r) for r in rs])
        med = float(np.median(Fs))
        wc = [r["worst"] for r in rs if r.get("ok") is not False and np.isfinite(r.get("worst", np.inf))]
        p(f"  {f:10s}: worst-client CE {np.mean(wc) if wc else float('nan'):.4f}; median F {med:.4f}; D1 {sum(A.blowup(r) for r in rs)}; "
          f"D2 {int((Fs > med + D2_MARGIN).sum())}; steps/run {np.mean([sum(r['steps']) for r in rs if 'steps' in r]):.0f}")
    p("  Per-method report conventions: FedProx, FedAdam, MIFA, TrimMean use FedAvg-n reporting (a mid-round crash discards the client, weak clients keep their short top-only budgets); "
      "the COVER rows use the COVER allocation (equal-compute, full-depth weak clients) and server (1.0, 0.5) at lr0 0.2.")

out_path = os.path.join(RES, "..", "lm13p2_analysis.txt")
open(out_path, "w").write("\n".join(out) + "\n")
