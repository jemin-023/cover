"""Preregistered rules for COVER+AG on the small net (prereg_ag_smallnet.md). usage: python rules_ag.py ROWS.jsonl
Arms SAFE2 vs AG; worlds S2, REV; attacks none, flip, ipm, target by client 4. Non-finite H/F counts as +inf."""
import sys
import json
import numpy as np

R = [json.loads(x) for x in open(sys.argv[1])]
idx = {(r["world"], r["attack"], r["arm"], r["seed"]): r for r in R}
WORLDS = ["S2", "REV"]
seeds = sorted({r["seed"] for r in R})


def v(r, k):
    x = r.get(k)
    return np.inf if x is None else float(x)


def paired(wd, at, key):
    return np.array([v(idx[(wd, at, "AG", s)], key) - v(idx[(wd, at, "SAFE2", s)], key) for s in seeds
                     if (wd, at, "AG", s) in idx and (wd, at, "SAFE2", s) in idx])


def damage(wd, at, arm):
    return np.array([v(idx[(wd, at, arm, s)], "H_PP2") - v(idx[(wd, "none", arm, s)], "H_PP2") for s in seeds
                     if (wd, at, arm, s) in idx and (wd, "none", arm, s) in idx])


def blows(wd, at, arm, key="blow_plain"):
    return sum(idx[(wd, at, arm, s)][key] for s in seeds if (wd, at, arm, s) in idx)


def mean(x):
    with np.errstate(invalid="ignore"):
        return float(np.mean(x)) if len(x) else float("nan")


n = len(seeds)
res = {}
# H1 IPM (primary): in each testable world (SAFE2 mean damage >= 0.05): AG mean damage <= 0.5 x SAFE2 mean damage and
# paired H_PP2 (AG - SAFE2) < 0 in >= 75 % of seeds. Needs >= 1 testable world.
h1, testable = True, 0
for wd in WORLDS:
    dS, dA = damage(wd, "ipm", "SAFE2"), damage(wd, "ipm", "AG")
    p = paired(wd, "ipm", "H_PP2")
    t = mean(dS) >= 0.05
    ok = (mean(dA) <= 0.5 * mean(dS)) and (np.sum(p < 0) >= 0.75 * len(p)) if t else None
    print(f"H1 {wd}: damage SAFE2 {mean(dS):+.4f} AG {mean(dA):+.4f} (ratio {mean(dA) / mean(dS):.3f}); paired dH "
          f"{mean(p):+.4f}, {int(np.sum(p < 0))}/{len(p)} < 0; testable {t}; ok {ok}")
    if t:
        testable += 1; h1 &= bool(ok)
res["H1"] = h1 and testable >= 1
# H2 flip: each world mean paired H_PP2 < 0, >= 70 % seeds negative, AG plain blow-ups <= SAFE2's.
h2 = True
for wd in WORLDS:
    p = paired(wd, "flip", "H_PP2")
    bA, bS = blows(wd, "flip", "AG"), blows(wd, "flip", "SAFE2")
    ok = mean(p) < 0 and np.sum(p < 0) >= 0.7 * len(p) and bA <= bS
    print(f"H2 {wd}: paired dH {mean(p):+.4f}, {int(np.sum(p < 0))}/{len(p)} < 0; plain blow-ups AG {bA} SAFE2 {bS}; ok {ok}")
    h2 &= bool(ok)
res["H2"] = h2
# H3 no-attack cost: each world mean paired F_PP2 and H_PP2 <= +0.015; AG plain blow-ups <= SAFE2 + 1.
h3 = True
for wd in WORLDS:
    pF, pH = paired(wd, "none", "F_PP2"), paired(wd, "none", "H_PP2")
    bA, bS = blows(wd, "none", "AG"), blows(wd, "none", "SAFE2")
    ok = mean(pF) <= 0.015 and mean(pH) <= 0.015 and bA <= bS + 1
    print(f"H3 {wd}: dF_PP2 {mean(pF):+.4f} dH_PP2 {mean(pH):+.4f}; plain blow-ups AG {bA} SAFE2 {bS}; ok {ok}")
    h3 &= bool(ok)
res["H3"] = h3
# H4 target (no-harm check): each world mean paired H_PP2 <= +0.05.
h4 = True
for wd in WORLDS:
    p = paired(wd, "target", "H_PP2")
    ok = mean(p) <= 0.05
    print(f"H4 {wd}: paired dH {mean(p):+.4f} (median {float(np.median(p)) if len(p) else float('nan'):+.4f}); ok {ok}")
    h4 &= bool(ok)
res["H4"] = h4
print(f"seeds {n} ({seeds[0]}-{seeds[-1]}); rows {len(R)}")
print("RESULT:", res, "-> ALL PASS" if all(res.values()) else "-> NOT ALL PASS")
