"""POST HOC checks on DR1 rows (written after the rows were read; not covered by prereg_dr1.md, rule R7).

usage: py -3 -I posthoc_dr1.py <dir with dr1_w*.jsonl>
1. every D1 eval mark: scenario, arm, seed, round, excess over the untrained mean CE;
2. worst eval mark minus untrained CE, plain and PP2 (PP2 rows only carry marks 24-39);
3. largest per-round trace excursion vs the same arm's X run over ALL rounds 0-39 (the frozen spike uses 15-39,
   which misses churn's early rounds), with the round it happens in;
4. SAFE2 reporter counts (nrep) at its largest excursions in X~CH and X~DM.
"""
import glob
import json
import os
import sys

import numpy as np

S = "COVER-rtr2-r0-clip"
ARMS = [S, S + "~pm", "FedNova-clip", "FedAvg-n"]
SCEN = ["X", "X~CH", "X~DM", "X~S8", "X~D0", "X~RJ"]
SEEDS = [600, 601, 602, 603]

rows = [json.loads(l) for f in sorted(glob.glob(os.path.join(sys.argv[1], "dr1_w*.jsonl"))) for l in open(f)]
R = {(r["scen"], r["arm"], r["seed"]): r for r in rows}


def marks(r):
    base = float(np.mean(r["base_pc"]))
    return [(t, float(np.mean(c)) - base) for t, c in r["hist"]]


print("== 1. D1 eval marks (mean CE above untrained)")
for r in rows:
    over = [(t, round(e, 3)) for t, e in marks(r) if e > 0]
    if over:
        print(f"  {r['scen']:5s} {r['arm']:28s} seed {r['seed']}  {over}")

print("\n== 2. worst eval mark - untrained CE (max over 4 seeds); PP2 marks are 24-39 only")
for sc in SCEN:
    for a in ARMS:
        w = [max(max(e for _, e in marks(R[(sc, a + d, s)])) for s in SEEDS) for d in ("", "+PP2")]
        print(f"  {sc:5s} {a:24s} plain {w[0]:+.3f}  PP2 {w[1]:+.3f}")

print("\n== 3. all-rounds trace spike vs X (per seed) and its round")
for sc in ["X~CH", "X~DM", "X~S8", "X~D0", "X~RJ"]:
    for a in ARMS:
        v, at = [], []
        for s in SEEDS:
            d = np.array(R[(sc, a, s)]["trace"]).mean(1) - np.array(R[("X", a, s)]["trace"]).mean(1)
            v.append(round(float(d.max()), 2))
            at.append(int(d.argmax()))
        print(f"  {sc:5s} {a:24s} {v} at rounds {at}")

print("\n== 4. SAFE2 reporters in the 3 largest-excursion rounds (nrep)")
for sc in ["X~CH", "X~DM"]:
    for s in SEEDS:
        r = R[(sc, S, s)]
        d = np.array(r["trace"]).mean(1) - np.array(R[("X", S, s)]["trace"]).mean(1)
        top = sorted(np.argsort(d)[-3:].tolist())
        print(f"  {sc:5s} seed {s}: rounds {top} excursion {[round(float(d[t]), 2) for t in top]} "
              f"nrep {[r['nrep'][t] for t in top]}")

print("\n== 5. rounds whose per-round trace mean CE is above the untrained mean CE (rough: trace = 48-seq subset,")
print("      base_pc = full test set); seeds with any such round")
for sc in ["X", "X~CH", "X~DM", "X~S8", "X~D0", "X~RJ"]:
    for a in ARMS:
        hits = []
        for s in SEEDS:
            r = R[(sc, a, s)]
            d = np.array(r["trace"]).mean(1) - float(np.mean(r["base_pc"]))
            hits.append([(t, round(float(d[t]), 2)) for t in range(len(d)) if d[t] > 0])
        n = sum(bool(h) for h in hits)
        print(f"  {sc:5s} {a:24s} seeds over {n}/4  {hits if n else ''}")
