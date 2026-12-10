"""analyze_lm11.py - applies the rules of code/results/lm/prereg_lm11.md as written (primary B1, B2, B3 with Holm; secondary
and C0/C3/C4 reports). Written before any LM11 row was read.
usage: .venv-lm/bin/python code/lm/analyze_lm11.py [results_dir]   (default code/results/lm/lm11; files lm11*_w*.jsonl, lm11_selection.json)
Writes <results_dir>/../lm11_analysis.txt. Reuses the LM10 helpers (F, blowup, rho, G0, wil, holm, fmt)."""
import glob
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze_lm10 as A   # noqa: E402  (import-safe: main() is guarded)

HERE = os.path.dirname(os.path.abspath(__file__))
RES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "results", "lm", "lm11")
CS, C0S = range(238, 258), (236, 237)
COVER, NOVA, NAIVE, NOWEAK = "COVER-rtr2-r0-clip", "FedNova-clip", "FedAvg-n", "NoWeak-rtr2-r0-clip"
D2_MARGIN = 0.08

# rows keyed by (tag, world, arm, seed, exclude); tag = file prefix before "_w" (lm11, lm11c0, lm11t, lm11d, lm11r, lm11l)
R = {}
for f in sorted(glob.glob(os.path.join(RES, "lm11*_w*.jsonl"))):
    tag = os.path.basename(f).split("_w")[0]
    for line in open(f):
        r = json.loads(line)
        if r["arm"].endswith("+PP2"):
            continue
        R[(tag, r["world"], r["arm"], r["seed"], r.get("exclude"))] = r
out = []


def p(s=""):
    print(s)
    out.append(s)


def get(tag, w, arm, s, ex=None):
    return R.get((tag, w, arm, s, ex))


def dF(tag_a, arm_a, tag_b, arm_b, w, seeds=CS):
    d = []
    for s in seeds:
        a, b = get(tag_a, w, arm_a, s), get(tag_b, w, arm_b, s)
        if a is not None and b is not None:
            d.append(A.F(a) - A.F(b))
    return d


def flags(tag, w, arm, seeds=CS):
    rows = [get(tag, w, arm, s) for s in seeds]
    rows = [r for r in rows if r is not None]
    if not rows:
        return None
    Fs = np.array([A.F(r) for r in rows])
    med = float(np.median(Fs))
    d1 = [r["seed"] for r in rows if A.blowup(r)]
    d2 = [r["seed"] for r in rows if A.F(r) > med + D2_MARGIN]
    return len(rows), med, d1, d2


p("LM11 analysis (prereg_lm11.md). F = plain-deploy xent at T = 40, lower is better; COVER = COVER-rtr2-r0-clip.")
cnt = {}
for (tag, w, arm, s, ex) in R:
    cnt[(tag, w, arm)] = cnt.get((tag, w, arm), 0) + 1
p("rows: " + "; ".join(f"{t}/{w}/{a}: {n}" for (t, w, a), n in sorted(cnt.items())))

# ---- C0 grid
p("\n== C0: FedAvg-n grid (seeds 236-237), mean F over the two seeds; non-finite = 10")
sel_file = os.path.join(RES, "lm11_selection.json")
sel = json.load(open(sel_file)) if os.path.exists(sel_file) else None
for w in ("X", "QX"):
    cfgs = {}
    for (tag, ww, arm, s, ex), r in R.items():
        if tag == "lm11c0" and ww == w and s in C0S:
            cfgs.setdefault((r["lr0"], r["hp"][0]), []).append(A.F(r))
    for (lr, es), v in sorted(cfgs.items()):
        p(f"  {w}: lr0 {lr:.4f} eta_s {es:.4f}  n={len(v)}  mean F {np.mean(v):.4f}")
p(f"  selection written by the kernel: {sel}")

# ---- primary rules
p("\n== Primary rules (one-sided exact Wilcoxon, d = F(COVER) - F(other) < 0, Holm over B1-B3, alpha .05)")
prim = {"B1": (dF("lm11", COVER, "lm11t", NAIVE, "X"), "X: COVER vs FedAvg-n tuned"),
        "B2": (dF("lm11", COVER, "lm11t", NAIVE, "QX"), "QX: COVER vs FedAvg-n tuned"),
        "B3": (dF("lm11", COVER, "lm11d", NOWEAK, "X"), "X: COVER vs NoWeak (drop at deadline)")}
tests = {k: A.wil(v[0]) for k, v in prim.items()}
adj = A.holm({k: t["p"] for k, t in tests.items() if t is not None}) if any(tests.values()) else {}
verdict = {}
for k, (d, label) in prim.items():
    t = tests[k]
    ok = t is not None and t["n"] == 20 and adj.get(k, 1.0) < 0.05 and t["mean"] < 0
    verdict[k] = ok
    p(f"  {k} [{label}] {A.fmt(t, adj.get(k))} -> {A.pf(ok)}" + ("" if t is None or t["n"] == 20 else "  (incomplete: counts as FAIL)"))
p("PRIMARY: " + ("ALL PASS" if all(verdict.values()) else "NOT ALL PASS") + "  " + str({k: A.pf(v) for k, v in verdict.items()}))

# ---- secondary
p("\n== Secondary (no claim on failure)")
sec = [("X", "lm11", COVER, "lm11", NAIVE, "COVER vs FedAvg-n untuned"), ("QX", "lm11", COVER, "lm11", NAIVE, "COVER vs FedAvg-n untuned"),
       ("X", "lm11", COVER, "lm11", NOVA, "COVER vs FedNova-clip"), ("QX", "lm11", COVER, "lm11", NOVA, "COVER vs FedNova-clip"),
       ("X", "lm11t", NAIVE, "lm11", NAIVE, "FedAvg-n tuned vs untuned"), ("QX", "lm11t", NAIVE, "lm11", NAIVE, "FedAvg-n tuned vs untuned"),
       ("X", "lm11d", NOWEAK, "lm11", NOVA, "NoWeak vs FedNova-clip")]
for w, ta, a, tb, b, label in sec:
    p(f"  [{w}] {label}: F {A.fmt(A.wil(dF(ta, a, tb, b, w)))}")
for w in ("X", "QX"):
    for tag, arm in (("lm11", COVER), ("lm11", NOVA), ("lm11", NAIVE), ("lm11t", NAIVE), ("lm11d", NOWEAK)):
        f = flags(tag, w, arm)
        if f:
            p(f"  [{w}] {tag}/{arm}: n={f[0]} median F {f[1]:.4f}  D1 {len(f[2])} {f[2]}  D2 {len(f[3])} {f[3]}")
p("  weak-client CE in X (clients 3-4, mean of pc[3:]), COVER vs NoWeak: " +
  A.fmt(A.wil([float(np.mean(get('lm11', 'X', COVER, s)['pc'][3:])) - float(np.mean(get('lm11d', 'X', NOWEAK, s)['pc'][3:]))
               for s in CS if get('lm11', 'X', COVER, s) and get('lm11d', 'X', NOWEAK, s)])))
p("  client-0 influence rho_0 in QX (mean over seeds; 1 = an equal reporter's share):")
for tag, arm in (("lm11", COVER), ("lm11", NOVA), ("lm11", NAIVE), ("lm11t", NAIVE)):
    v = [A.rho(get(tag, "QX", arm, s), 0) for s in CS if get(tag, "QX", arm, s)]
    v = [x for x in v if np.isfinite(x)]
    if v:
        p(f"    {tag}/{arm}: rho_0 mean {np.mean(v):.3f} median {np.median(v):.3f} (n={len(v)})")

# ---- C4 noise floor
p("\n== C4 noise floor: same-seed re-execution (lm11r) vs first run (lm11), world X, seeds 238-240")
for arm in (COVER, NOVA):
    dl = []
    for s in (238, 239, 240):
        a, b = get("lm11r", "X", arm, s), get("lm11", "X", arm, s)
        if a is not None and b is not None:
            dl.append(abs(A.F(a) - A.F(b)))
    if dl:
        p(f"  {arm}: n={len(dl)} max |dF| {max(dl):.5f} mean |dF| {np.mean(dl):.5f}")

# ---- C3 LOO
p("\n== C3 retrained leave-one-out in QX, seeds 238-242: dF_k = F(without k) - F(with k, from C1), mean over seeds (n shown)")
for arm in (COVER, NOVA, NAIVE):
    cells = []
    for k in range(5):
        v = [A.F(get("lm11l", "QX", arm, s, k)) - A.F(get("lm11", "QX", arm, s)) for s in range(238, 243)
             if get("lm11l", "QX", arm, s, k) is not None and get("lm11", "QX", arm, s) is not None]
        cells.append(f"k{k} {np.mean(v):+.4f} (n={len(v)})" if v else f"k{k} missing")
    p(f"  {arm}: " + "  ".join(cells))

open(os.path.join(RES, "..", "lm11_analysis.txt"), "w").write("\n".join(out) + "\n")
