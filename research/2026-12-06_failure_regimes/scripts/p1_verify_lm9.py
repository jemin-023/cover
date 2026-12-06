"""Phase 1 check: recompute LM9 paired numbers straight from the rows (research/d1/lm9_res/*.jsonl).

Recomputes the LM9 paired numbers quoted in the snapshot (no new runs).
Prints per-world paired differences, worst/weak and per-client gains. Usage: py -3 -I scripts/p1_verify_lm9.py <repo root>
"""
import glob
import json
import os
import sys

import numpy as np

root = sys.argv[1] if len(sys.argv) > 1 else "."
rows = []
for f in sorted(glob.glob(os.path.join(root, "research/d1/lm9_res/lm9_w*.jsonl"))):
    with open(f, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                r = json.loads(line)
                r["_file"] = os.path.basename(f)
                rows.append(r)
print(f"rows {len(rows)}; files {sorted({r['_file'] for r in rows})}")

key = {}
dups = 0
for r in rows:
    k = (r["world"], r["arm"], r["seed"])
    if k in key:
        dups += 1
    key[k] = r
print(f"duplicate (world, arm, seed) keys: {dups}")
arms = sorted({r["arm"] for r in rows})
print("arms:", arms)

SAFE2, NOVA, NAIVE, TR2 = "COVER-rtr2-r0-clip", "FedNova-clip", "FedAvg-n", "COVER-tr2-clip"


def paired(w, a, b, field="xent"):
    d = []
    for s in range(170, 190):
        ra, rb = key.get((w, a, s)), key.get((w, b, s))
        if ra is None or rb is None:
            continue
        d.append(ra[field] - rb[field])
    d = np.array(d)
    if len(d) == 0:
        return "n=0"
    return f"n={len(d)} mean {d.mean():+.4f} median {np.median(d):+.4f} wins {(d < 0).sum()}/{len(d)}"


for w in ["X", "H", "L", "S1"]:
    print(f"== {w}")
    for a in [SAFE2, SAFE2 + "+PP2", NOVA, NOVA + "+PP2", NAIVE, NAIVE + "+PP2", TR2 + "+PP2"]:
        v = [key[(w, a, s)]["xent"] for s in range(170, 190) if (w, a, s) in key]
        print(f"  {a:26s} n={len(v):2d} median F {np.median(v):.4f}" if v else f"  {a:26s} n=0")
    for a, b in [(SAFE2, NOVA), (SAFE2, NAIVE), (SAFE2 + "+PP2", NAIVE + "+PP2"), (SAFE2 + "+PP2", TR2 + "+PP2"),
                 (SAFE2 + "+PP2", NOVA + "+PP2"), (SAFE2 + "+PP2", SAFE2)]:
        print(f"  {a} - {b}: {paired(w, a, b)}")
    for fld in ["worst", "weak"]:
        print(f"  [{fld}] SAFE2 - FedNova-clip: {paired(w, SAFE2, NOVA, fld)} | SAFE2+PP2 - FedNova-clip+PP2: "
              f"{paired(w, SAFE2 + '+PP2', NOVA + '+PP2', fld)}")
    # per-client gain of SAFE2 vs FedNova-clip (client 0..4)
    pcs = []
    for s in range(170, 190):
        ra, rb = key.get((w, SAFE2, s)), key.get((w, NOVA, s))
        if ra and rb:
            pcs.append(np.array(ra["pc"]) - np.array(rb["pc"]))
    if pcs:
        pcs = np.array(pcs)
        print("  per-client SAFE2 - FedNova-clip, median:", " ".join(f"{x:+.3f}" for x in np.median(pcs, 0)),
              "| wins:", " ".join(f"{(pcs[:, k] < 0).sum()}/{len(pcs)}" for k in range(pcs.shape[1])))
