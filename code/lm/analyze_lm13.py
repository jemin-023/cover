"""analyze_lm13.py - applies prereg_lm13.md as written (LM13-A: FedAvg-n grid extension to lower lr0; tuned rerun only where the winner changes).
usage: .venv-lm/bin/python code/lm/analyze_lm13.py [lm13_dir]  (default code/results/lm/lm13: lm13*_w*.jsonl, lm13_selection.json; LM11 COVER rows in ../lm11, LM12 grid rows in ../lm12)"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze_lm10 as A  # noqa: E402

RES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "results", "lm", "lm13")
RES11, RES12 = os.path.join(RES, "..", "lm11"), os.path.join(RES, "..", "lm12")
COVER, NAIVE = "COVER-rtr2-r0-clip", "FedAvg-n"
S11 = range(238, 258)
out = []


def p(s=""):
    print(s)
    out.append(s)


def rows(pattern, res):
    R = []
    for f in sorted(glob.glob(os.path.join(res, pattern))):
        R += [json.loads(l) for l in open(f)]
    return [r for r in R if not r["arm"].endswith("+PP2")]


R13c = [r for r in rows("lm13c0*_w*.jsonl", RES) if r["arm"] == NAIVE and r["seed"] in (236, 237)]
prior = json.load(open(os.path.join(RES12, "lm12_selection.json")))["grid"]       # "X|0.02|1.0": [mean F, n]
p("LM13-A analysis (prereg_lm13.md). F = plain-deploy xent at T = 40, lower is better.")
sel = {}
for w in ("X", "QX"):
    cells = {}
    for k, (m, n) in prior.items():
        ww, lr, es = k.split("|")
        if ww == w and n == 2:
            cells[(float(lr), float(es))] = m
    for lr in (0.00632, 0.002):
        for es in (1.0, 3.1623):
            v = [r["xent"] if np.isfinite(r["xent"]) else 10.0 for r in R13c if r["world"] == w and abs(r["lr0"] - lr) < 1e-9 and abs(r["hp"][0] - es) < 1e-9]
            if len(v) == 2:
                cells[(lr, es)] = float(np.mean(v))
    p(f"\n== {w}: {len(cells)} of 12 cells with data (LM11/LM12 cells from lm12_selection.json)")
    for (lr, es), m in sorted(cells.items()):
        p(f"  lr0 {lr:<8} eta_s {es:<7} mean F {m:.4f}")
    best = min(((m, lr, es) for (lr, es), m in cells.items()))
    sel[w] = dict(F=best[0], lr0=best[1], eta_s=best[2])
    edge = "  (new lower edge: optimum still not established)" if best[1] <= 0.002 + 1e-12 else ""
    p(f"  -> winner lr0 {best[1]} eta_s {best[2]} F {best[0]:.4f}; {'UNCHANGED (0.02, 1.0): interior optimum' if (abs(best[1]-0.02)<1e-9 and best[2]==1.0) else 'CHANGED'}{edge}")
sf = os.path.join(RES, "lm13_selection.json")
if os.path.exists(sf):
    ks = json.load(open(sf))["selection"]
    p(f"  kernel's own selection: {ks}")
R11 = {(r["world"], r["seed"]): r for r in rows("lm11*_w*.jsonl", RES11) if r["arm"] == COVER and abs(r["lr0"] - 0.2) < 1e-9}
R13t = rows("lm13t_w*.jsonl", RES)
rerun = [w for w in ("X", "QX") if any(r["world"] == w for r in R13t)]
if rerun:
    p("\n== LM13-A3 rules (tuned rerun; one-sided exact Wilcoxon d = F(COVER) - F(FedAvg-n at new winner) < 0, Holm, alpha .05, n = 20)")
    tests = {}
    for w in rerun:
        T = {r["seed"]: r for r in R13t if r["world"] == w and abs(r["lr0"] - sel[w]["lr0"]) < 1e-9 and abs(r["hp"][0] - sel[w]["eta_s"]) < 1e-9}
        d = [A.F(R11[(w, s)]) - A.F(T[s]) for s in S11 if (w, s) in R11 and s in T]
        tests[w] = A.wil(d)
    adj = A.holm({w: t["p"] for w, t in tests.items() if t})
    for w in rerun:
        t = tests[w]
        ok = t is not None and t["n"] == 20 and adj[w] < 0.05 and t["mean"] < 0
        p(f"  {'B1pp' if w == 'X' else 'B2pp'} [{w}: COVER vs FedAvg-n lr0 {sel[w]['lr0']} eta_s {sel[w]['eta_s']}] {A.fmt(t, adj[w]) if t else 'no rows'} -> {A.pf(ok)}")
else:
    p("\n== LM13-A3: no rerun rows (winner unchanged, or rerun not yet run).")
open(os.path.join(RES, "..", "lm13_analysis.txt"), "w").write("\n".join(out) + "\n")
