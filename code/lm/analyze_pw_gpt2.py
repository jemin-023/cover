"""analyze_pw_gpt2.py - frozen reading rules of research/d2/2026-12-11_dropout/prereg_pw_gpt2.md (COVER+PW on GPT-2,
d1 queue 2026-12-11). Written before any row of the test existed. numpy only.
  python -I code/lm/analyze_pw_gpt2.py <dir with pwg_w*.jsonl>
Block A = seeds 604-623 (decides the verdict), block B = 624-649 (filler; reported separately and pooled, no new verdict).
"""
import glob
import json
import os
import sys

import numpy as np

SAFE2, PW = "COVER-rtr2-r0-clip", "COVER-rtr2-r0-clip~pw"
BLOCK_A, BLOCK_B = list(range(604, 624)), list(range(624, 650))
RISE = 0.25          # blow-up: per-round trace mean rises > RISE nats above its running minimum (rounds 1-39)

rows = {}
for f in sorted(glob.glob(os.path.join(sys.argv[1], "pwg_w*.jsonl"))):
    for line in open(f):
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        dep = "PP2" if r["arm"].endswith("+PP2") else "plain"
        rows[(r["scen"], r["arm"].removesuffix("+PP2"), r["seed"], dep)] = r


def ok(r):
    return r is not None and r.get("ok", True) and np.isfinite(r["xent"])


def F(r):
    return r["xent"] if ok(r) else float("inf")


def d1(r):                                   # DR1 definition: an eval mark above the untrained mean CE (or non-finite)
    if not ok(r):
        return True
    base = float(np.mean(r["base_pc"]))
    return any(float(np.mean(c)) > base for _, c, *_ in r["hist"])


def rise(r):                                 # largest rise of the per-round trace mean above its running minimum
    if not ok(r) or "trace" not in r:
        return float("inf")
    m = np.array(r["trace"]).mean(1)
    run = np.minimum.accumulate(m)
    return float(np.max(m[1:] - run[:-1]))


def blow(r):
    return d1(r) or rise(r) > RISE


def complete(seeds):
    return [s for s in seeds if all((w, a, s, dep) in rows for w in ("X~CH", "X") for a in (SAFE2, PW) for dep in ("plain", "PP2"))]


def mean(xs):
    xs = np.array(xs, float)
    return float(np.mean(xs)) if len(xs) else float("nan")


def report(seeds, label, verdict):
    n = len(seeds)
    print(f"\n=== {label}: {n} complete paired seeds {seeds[:3]}{'...' if n > 3 else ''}")
    if n == 0:
        return
    g = lambda w, a, s, dep: rows[(w, a, s, dep)]
    bS = sum(blow(g("X~CH", SAFE2, s, "plain")) for s in seeds)
    bP = sum(blow(g("X~CH", PW, s, "plain")) for s in seeds)
    dS = sum(d1(g("X~CH", SAFE2, s, "plain")) for s in seeds)
    dP = sum(d1(g("X~CH", PW, s, "plain")) for s in seeds)
    testable = bS >= 4
    h1 = testable and bP <= 0.5 * bS and bP < bS
    rs = [rise(g("X~CH", PW, s, "plain")) - rise(g("X~CH", SAFE2, s, "plain")) for s in seeds]
    print(f"H1 churn plain blow-ups (D1 mark or trace rise > {RISE}): SAFE2 {bS}/{n}, PW {bP}/{n} (D1 marks only {dS} vs {dP});"
          f" testable {testable}; rule PW <= 0.5 x SAFE2 and fewer -> {'PASS' if h1 else 'FAIL' if testable else 'NOT TESTABLE'}")
    print(f"   descriptive: paired max-rise PW - SAFE2 mean {mean([x for x in rs if np.isfinite(x)]):+.4f}, negative {sum(x < 0 for x in rs)}/{n}")
    dX = [F(g("X", PW, s, "PP2")) - F(g("X", SAFE2, s, "PP2")) for s in seeds]
    h2 = mean(dX) <= 0.010
    print(f"H2 no-event cost: X mean paired PP2 dF {mean(dX):+.4f} (rule <= +0.010) -> {'PASS' if h2 else 'FAIL'}; "
          f"PW worse on {sum(x > 0 for x in dX)}/{n}")
    dC = [F(g("X~CH", PW, s, "PP2")) - F(g("X~CH", SAFE2, s, "PP2")) for s in seeds]
    pS = sum(d1(g("X~CH", SAFE2, s, "PP2")) for s in seeds)
    pP = sum(d1(g("X~CH", PW, s, "PP2")) for s in seeds)
    h3 = mean(dC) <= 0.010 and pP <= pS
    print(f"H3 churn deployed model: CH mean paired PP2 dF {mean(dC):+.4f} (rule <= +0.010), PP2 D1 PW {pP} vs SAFE2 {pS} "
          f"(rule PW <= SAFE2) -> {'PASS' if h3 else 'FAIL'}; PW better on {sum(x < 0 for x in dC)}/{n}")
    xS = sum(blow(g("X", SAFE2, s, "plain")) for s in seeds)
    xP = sum(blow(g("X", PW, s, "plain")) for s in seeds)
    h4 = xP <= xS + 1
    print(f"H4 no-event stability: X plain blow-ups PW {xP} vs SAFE2 {xS} (rule PW <= SAFE2 + 1) -> {'PASS' if h4 else 'FAIL'}")
    for w in ("X~CH", "X"):
        for dep in ("plain", "PP2"):
            d = [F(g(w, PW, s, dep)) - F(g(w, SAFE2, s, dep)) for s in seeds]
            print(f"   {w:5s} {dep:5s} F SAFE2 {mean([F(g(w, SAFE2, s, dep)) for s in seeds]):.4f} PW "
                  f"{mean([F(g(w, PW, s, dep)) for s in seeds]):.4f} dF mean {mean(d):+.4f} median {float(np.median(d)):+.4f}")
    npw = [g("X~CH", PW, s, "plain").get("n_pw", 0) for s in seeds]
    print(f"   cut-short reports rescaled per CH run (PW): mean {mean(npw):.1f}; X: "
          f"{mean([g('X', PW, s, 'plain').get('n_pw', 0) for s in seeds]):.1f}")
    if verdict:
        allp = h1 and h2 and h3 and h4
        full = n == len(BLOCK_A)
        print(f"VERDICT (block A): {'ALL PASS' if allp else 'NOT ALL PASS'}" + ("" if full else
              f"  [INCOMPLETE: {n}/{len(BLOCK_A)} seeds; per prereg this is exploratory only, no verdict]"))


print(f"rows {len(rows)}")
report(complete(BLOCK_A), "Block A (seeds 604-623, preregistered decision)", True)
report(complete(BLOCK_B), "Block B (seeds 624-649, filler, descriptive)", False)
report(complete(BLOCK_A + BLOCK_B), "Pooled A+B (descriptive)", False)
