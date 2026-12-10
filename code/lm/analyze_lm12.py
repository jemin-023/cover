"""analyze_lm12.py - applies prereg_lm12.md as written (LM12-A C0 completion + A2 tuned rerun, LM12-B WAIT-E B4, LM12-C5 rules C5a-c with Holm,
LM12-D dense curves, LM12-E bf16 noise floor). Written before any LM12 row was read.
usage: .venv-lm/bin/python code/lm/analyze_lm12.py [results_dir]   (default code/results/lm/lm12: lm12*_w*.jsonl, lm12_selection.json, text_lm12*.jsonl;
LM11 rows are read from ../lm11). Writes <results_dir>/../lm12_analysis.txt."""
import glob
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze_lm10 as A   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "results", "lm", "lm12")
RES11 = os.path.join(RES, "..", "lm11")
COVER, NOVA, NAIVE, NOWEAK, WAITE = "COVER-rtr2-r0-clip", "FedNova-clip", "FedAvg-n", "NoWeak-rtr2-r0-clip", "full-same-rtr2-r0-clip"
S11 = range(238, 258)
C0S = (236, 237)
D2_MARGIN = 0.08
out = []


def p(s=""):
    print(s)
    out.append(s)


def load(pattern, res, rows=None):
    R = {}
    for f in sorted(glob.glob(os.path.join(res, pattern))):
        tag = os.path.basename(f).split("_w")[0]
        for line in open(f):
            r = json.loads(line)
            if r["arm"].endswith("+PP2"):
                continue
            if rows is not None:
                rows.append((tag, r))                       # every row, incl. those that share a key but differ in hp (the C0 grid)
            R[(tag, r["world"], r["arm"], r["seed"], round(r["lr0"], 6), r.get("exclude"))] = r
    return R


ALL = []
R12 = load("lm12*_w*.jsonl", RES, ALL)
R11 = load("lm11*_w*.jsonl", RES11, ALL)


def get(R, tag, w, arm, s, lr0=0.2):
    return R.get((tag, w, arm, s, round(lr0, 6), None))


def dF(Ra, ta, w, a, la, Rb, tb, b, lb, seeds):
    d = []
    for s in seeds:
        x, y = get(Ra, ta, w, a, s, la), get(Rb, tb, w, b, s, lb)
        if x is not None and y is not None:
            d.append(A.F(x) - A.F(y))
    return d


def flags(rows):
    rows = [r for r in rows if r is not None]
    if not rows:
        return None
    Fs = np.array([A.F(r) for r in rows])
    med = float(np.median(Fs))
    return len(rows), med, [r["seed"] for r in rows if A.blowup(r)], [r["seed"] for r in rows if A.F(r) > med + D2_MARGIN]


cnt = {}
for k in R12:
    cnt[(k[0], k[1], k[2])] = cnt.get((k[0], k[1], k[2]), 0) + 1
p("LM12 analysis (prereg_lm12.md). F = plain-deploy xent at T = 40, lower is better; COVER = COVER-rtr2-r0-clip.")
p("rows: " + "; ".join(f"{t}/{w}/{a}: {n}" for (t, w, a), n in sorted(cnt.items())))

# ================================================================ A: C0 completion + A2
p("\n== LM12-A: FedAvg-n grid (seeds 236-237), mean F over the two seeds, non-finite = 10 (LM11 rows: lr0 0.0632; LM12 rows: the other lr0)")
GRID = [(lr, es) for lr in (0.02, 0.0632, 0.2, 0.6325) for es in (1.0, 3.1623)]
sel = {}
for w in ("X", "QX"):
    best = None
    for lr, es in GRID:
        v = []
        for tag, r in ALL:
            if tag in ("lm11c0", "lm12c0a", "lm12c0b", "lm12c0c") and r["world"] == w and r["arm"] == NAIVE and r["seed"] in C0S \
                    and abs(r["lr0"] - lr) < 1e-9 and abs(r["hp"][0] - es) < 1e-9:
                v.append(A.F(r))
        m = float(np.mean(v)) if len(v) == 2 else None
        p(f"  {w}: lr0 {lr:.4f} eta_s {es:.4f}  n={len(v)}  mean F " + (f"{m:.4f}" if m is not None else "missing"))
        key = (m if m is not None else 99.0, lr, es)
        if best is None or key < best:
            best = key
    sel[w] = dict(F=best[0], lr0=best[1], eta_s=best[2])
    edge = " (new lower edge: optimum not established)" if abs(best[1] - 0.02) < 1e-9 else ""
    same = abs(best[1] - 0.0632) < 1e-9 and abs(best[2] - 1.0) < 1e-9
    p(f"  -> {w} winner lr0 {best[1]} eta_s {best[2]} F {best[0]:.4f}; {'same as the LM11 tuned config' if same else 'DIFFERENT from the LM11 tuned config'}{edge}")
sf = os.path.join(RES, "lm12_selection.json")
if os.path.exists(sf):
    ks = json.load(open(sf))["selection"]
    p(f"  kernel's own selection: {ks}  (agrees with this script: {all(abs(ks[w]['lr0'] - sel[w]['lr0']) < 1e-9 and abs(ks[w]['eta_s'] - sel[w]['eta_s']) < 1e-9 for w in sel)})")
a2 = {w: dF(R11, "lm11", w, COVER, 0.2, R12, "lm12t", NAIVE, sel[w]["lr0"], S11) for w in ("X", "QX")}
rerun = [w for w in ("X", "QX") if any(get(R12, "lm12t", w, NAIVE, s, sel[w]["lr0"]) for s in S11)]
if rerun:
    p("\n== LM12-A2 rules (tuned rerun; one-sided exact Wilcoxon, d = F(COVER) - F(FedAvg-n re-tuned) < 0, Holm over the reran worlds, alpha .05, n = 20)")
    tests = {w: A.wil(a2[w]) for w in rerun}
    adj = A.holm({w: t["p"] for w, t in tests.items()})
    for w in rerun:
        t = tests[w]
        ok = t["n"] == 20 and adj[w] < 0.05 and t["mean"] < 0
        p(f"  {'B1p' if w == 'X' else 'B2p'} [{w}: COVER vs FedAvg-n lr0 {sel[w]['lr0']} eta_s {sel[w]['eta_s']}] {A.fmt(t, adj[w])} -> {A.pf(ok)}")
else:
    p("\n== LM12-A2: no rerun (winner unchanged in both worlds, or not yet run): LM11 B1/B2 stand with the statement that the 8-config grid selects the same config.")

# ================================================================ B: WAIT-E
p("\n== LM12-B: WAIT-E (full-same-rtr2-r0-clip, X, seeds 238-257) vs COVER (LM11 rows)")
dB = dF(R11, "lm11", "X", COVER, 0.2, R12, "lm12w", WAITE, 0.2, S11)
tB = A.wil(dB)
if tB is not None:
    ok = tB["n"] == 20 and tB["ci"][1] < 0.02
    p(f"  B4 [non-inferiority: upper 95% CI end of d < +0.02] {A.fmt(tB)} -> {A.pf(ok)}" + ("" if tB["n"] == 20 else "  (incomplete: counts as FAIL)"))
    wr = [get(R12, "lm12w", "X", WAITE, s) for s in S11]
    cr = [get(R11, "lm11", "X", COVER, s) for s in S11]
    p(f"  median F: COVER {np.median([A.F(r) for r in cr if r]):.4f}, WAIT-E {np.median([A.F(r) for r in wr if r]):.4f}; "
      f"D1 blow-ups WAIT-E {len(flags(wr)[2]) if flags(wr) else 'n/a'}")
    p(f"  worst-client CE: COVER {np.mean([r['worst'] for r in cr if r]):.4f}, WAIT-E {np.mean([r['worst'] for r in wr if r]):.4f}; "
      f"steps executed per run (mean): COVER {np.mean([sum(r['steps']) for r in cr if r]):.0f}, WAIT-E {np.mean([sum(r['steps']) for r in wr if r]):.0f}")
else:
    p("  no rows yet")

# ================================================================ C5
p("\n== LM12-C5: N = 20, 5 sampled per round (X20), seeds 261-270")
C5S = range(261, 271)
SPEC = {"COVER": (COVER, 0.2), "FedNova-clip": (NOVA, 0.2), "NoWeak": (NOWEAK, 0.2), "FedAvg-n tuned": (NAIVE, 0.02), "FedAvg-n untuned": (NAIVE, 0.2)}
g5 = lambda name, s: get(R12, "lm12c5", "X20", SPEC[name][0], s, SPEC[name][1])
prim = {"C5a": ("COVER", "FedNova-clip"), "C5b": ("COVER", "FedAvg-n tuned"), "C5c": ("COVER", "NoWeak")}
d5 = {k: [A.F(g5(a, s)) - A.F(g5(b, s)) for s in C5S if g5(a, s) and g5(b, s)] for k, (a, b) in prim.items()}
t5 = {k: A.wil(v) for k, v in d5.items() if len(v)}
if t5:
    adj = A.holm({k: t["p"] for k, t in t5.items()})
    ver = {}
    for k, (a, b) in prim.items():
        t = t5.get(k)
        ok = t is not None and t["n"] == 10 and adj.get(k, 1.0) < 0.05 and t["mean"] < 0
        ver[k] = ok
        p(f"  {k} [COVER vs {b}] {A.fmt(t, adj.get(k)) if t else 'missing'} -> {A.pf(ok)}" + ("" if t is None or t["n"] == 10 else "  (incomplete: counts as FAIL)"))
    p("PRIMARY C5: " + ("ALL PASS" if all(ver.values()) else "NOT ALL PASS") + "  " + str({k: A.pf(v) for k, v in ver.items()}))
    p("  secondary:")
    p("    COVER vs FedAvg-n untuned: " + A.fmt(A.wil([A.F(g5("COVER", s)) - A.F(g5("FedAvg-n untuned", s)) for s in C5S if g5("COVER", s) and g5("FedAvg-n untuned", s)])))
    for nm in SPEC:
        f = flags([g5(nm, s) for s in C5S])
        if f:
            p(f"    {nm}: n={f[0]} median F {f[1]:.4f}  D1 {len(f[2])} {f[2]}  D2 {len(f[3])} {f[3]}")
    for b in ("NoWeak", "FedNova-clip"):
        for tier in range(5):
            dd = [float(np.mean(np.asarray(g5("COVER", s)["pc"])[tier::5])) - float(np.mean(np.asarray(g5(b, s)["pc"])[tier::5]))
                  for s in C5S if g5("COVER", s) and g5(b, s)]
            if dd:
                p(f"    tier {tier} mean CE, COVER vs {b}: {A.fmt(A.wil(dd))}")
    # sampled-and-available clients per round (arm-independent: sampled, then the tier's availability), recomputed from the seeds
    AV = np.tile([1.0, 0.9, 0.8, 0.6, 0.5], 4)
    for s in list(C5S)[:0]:
        pass
    cnts = []
    for s in C5S:
        srng = np.random.default_rng(s)
        present = srng.random((40, 20)) < AV
        m = np.zeros((40, 20), bool)
        rng = np.random.default_rng([s, 4])
        for t in range(40):
            m[t, rng.choice(20, 5, replace=False)] = True
        cnts.append((present & m).sum(1))
    cnts = np.array(cnts)
    p(f"    sampled-and-available clients per round (before mid-round drops and NoWeak's skipping): mean {cnts.mean():.2f}, min {cnts.min()}, "
      f"rounds with none {(cnts == 0).sum()} of {cnts.size}")
else:
    p("  no rows yet")

# ================================================================ D: dense curves
p("\n== LM12-D: dense per-round curves (X, seeds 258-260; descriptive): median over seeds of mean-over-clients CE at rounds 1, 5, 10, 20, 30, 40")
RD = {k: r for k, r in R12.items() if k[0] == "lm12d"}
arms_d = sorted({(k[2], k[4]) for k in RD})
for arm, lr in arms_d:
    rs = [r for k, r in RD.items() if k[2] == arm and k[4] == lr]
    if not rs:
        continue
    cur = {}
    for r in rs:
        for t, c in r["hist"]:
            cur.setdefault(t + 1, []).append(float(np.mean(c)))
    pts = [e for e in (1, 5, 10, 20, 30, 40) if e in cur]
    p(f"  {arm} lr0 {lr}: n={len(rs)} points/run {len(rs[0]['hist'])}  " + "  ".join(f"r{e} {np.median(cur[e]):.3f}" for e in pts) + f"  final F {np.median([A.F(r) for r in rs]):.4f}")
tx = sorted(glob.glob(os.path.join(RES, "text_lm12d*.jsonl")))
p(f"  text files: {[os.path.basename(f) for f in tx]}; theta files: {len(glob.glob(os.path.join(RES, 'theta_lm12d_*.npz')))}")

# ================================================================ E: bf16
p("\n== LM12-E: bf16 device (d1) vs T4 fp16 first run (LM11), X, seeds 238-240 (descriptive)")
for arm in (COVER, NOVA):
    dd = []
    for s in (238, 239, 240):
        a, b = get(R12, "lm12e", "X", arm, s), get(R11, "lm11", "X", arm, s)
        if a is not None and b is not None:
            dd.append(A.F(a) - A.F(b))
    if dd:
        p(f"  {arm}: n={len(dd)} dF (bf16 - T4 fp16) {[round(x, 4) for x in dd]} max |dF| {max(abs(x) for x in dd):.4f} mean |dF| {np.mean(np.abs(dd)):.4f}")
    else:
        p(f"  {arm}: no rows yet")

open(os.path.join(RES, "..", "lm12_analysis.txt"), "w").write("\n".join(out) + "\n")
