"""analyze_ag_gpt2.py - frozen reading rules of research/d3/2026-12-11_influence/prereg_ag_gpt2.md (COVER+AG attack probe
on GPT-2, d1 queue 2026-12-11, EXPLORATORY). Written before any row of the probe existed. numpy only.
  python -I code/lm/analyze_ag_gpt2.py <dir with agg_w*.jsonl>
H = mean test CE of the honest clients 0-3 (attacker = client 4), F = all 5 clients (row xent); last-4-mark means.
Damage = H_PP2(attack) - H_PP2(X), same arm and seed. Paired dH = AG - SAFE2, same scenario and seed.
"""
import glob
import json
import os
import sys

import numpy as np

SAFE2, AG = "COVER-rtr2-r0-clip", "COVER-rtr2-r0-clip~ag"
SEEDS = [281, 282, 283, 284]
rows = {}
for f in sorted(glob.glob(os.path.join(sys.argv[1], "agg_w*.jsonl"))):
    for line in open(f):
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        dep = "PP2" if r["arm"].endswith("+PP2") else "plain"
        rows[(r["scen"], r["arm"].removesuffix("+PP2"), r["seed"], dep)] = r


def ok(r):
    return r is not None and r.get("ok", True) and np.isfinite(r["xent"])


def H(r):
    return float(np.mean(r["pc"][:4])) if ok(r) else float("inf")


def F(r):
    return r["xent"] if ok(r) else float("inf")


def d1(r):
    if not ok(r):
        return True
    base = float(np.mean(r["base_pc"]))
    return any(float(np.mean(c)) > base for _, c, *_ in r["hist"])


def m(xs):
    xs = [x for x in xs if np.isfinite(x)]
    return float(np.mean(xs)) if xs else float("nan")


seeds = [s for s in SEEDS if all((w, a, s, d) in rows for w in ("X", "X~ipm", "X~flip") for a in (SAFE2, AG) for d in ("plain", "PP2"))]
n = len(seeds)
print(f"rows {len(rows)}; complete seeds {seeds} ({n}/{len(SEEDS)}); EXPLORATORY probe, no confirmatory claim")
if n:
    g = lambda w, a, s, d="PP2": rows[(w, a, s, d)]
    dmS = [H(g("X~ipm", SAFE2, s)) - H(g("X", SAFE2, s)) for s in seeds]
    dmA = [H(g("X~ipm", AG, s)) - H(g("X", AG, s)) for s in seeds]
    dH = [H(g("X~ipm", AG, s)) - H(g("X~ipm", SAFE2, s)) for s in seeds]
    testable = m(dmS) >= 0.05
    h1 = testable and m(dmA) <= 0.5 * m(dmS) and sum(x < 0 for x in dH) >= int(np.ceil(0.75 * n))
    print(f"E1 IPM: SAFE2 mean damage {m(dmS):+.4f}, AG {m(dmA):+.4f} (ratio {m(dmA) / m(dmS) if m(dmS) else float('nan'):.3f});"
          f" paired dH {m(dH):+.4f}, AG better {sum(x < 0 for x in dH)}/{n}; testable (SAFE2 damage >= 0.05) {testable}"
          f" -> {'MET' if h1 else 'NOT MET' if testable else 'NOT TESTABLE'}")
    dF = [H(g("X~flip", AG, s)) - H(g("X~flip", SAFE2, s)) for s in seeds]
    bS = sum(d1(g("X~flip", SAFE2, s, "plain")) for s in seeds)
    bA = sum(d1(g("X~flip", AG, s, "plain")) for s in seeds)
    h2 = m(dF) < 0 and sum(x < 0 for x in dF) >= int(np.ceil(0.7 * n)) and bA <= bS
    print(f"E2 flip: paired dH {m(dF):+.4f}, AG better {sum(x < 0 for x in dF)}/{n}; plain D1 AG {bA} vs SAFE2 {bS} -> "
          f"{'MET' if h2 else 'NOT MET'}")
    cF = [F(g("X", AG, s)) - F(g("X", SAFE2, s)) for s in seeds]
    cH = [H(g("X", AG, s)) - H(g("X", SAFE2, s)) for s in seeds]
    h3 = m(cF) <= 0.015 and m(cH) <= 0.015
    print(f"E3 no-attack cost: dF_PP2 {m(cF):+.4f}, dH_PP2 {m(cH):+.4f} (rule <= +0.015 each) -> {'MET' if h3 else 'NOT MET'}")
    for w in ("X", "X~ipm", "X~flip"):
        for a in (SAFE2, AG):
            R = [g(w, a, s, "plain") for s in seeds]
            fire = np.sum([r.get("fire", [0, 0, 0, 0]) for r in R], 0)
            print(f"   {w:6s} {a[-3:] if a == AG else 'SAFE2':5s} H_PP2 {m([H(g(w, a, s)) for s in seeds]):.4f} "
                  f"F_PP2 {m([F(g(w, a, s)) for s in seeds]):.4f} plain D1 {sum(d1(r) for r in R)}/{n} "
                  f"fire honest {fire[0]}/{fire[1]} attacker {fire[2]}/{fire[3]}")
    print(f"SUMMARY (exploratory): E1 {'MET' if h1 else 'NOT MET'}, E2 {'MET' if h2 else 'NOT MET'}, E3 {'MET' if h3 else 'NOT MET'}"
          + ("" if n == len(SEEDS) else f"  [INCOMPLETE {n}/{len(SEEDS)} seeds]"))
