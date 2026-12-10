"""Summarise d3_smallnet rows: per world x attack x arm, mean H/F (plain, PP2), blow-ups, fire rates;
paired AG - SAFE2 and attack damage (attack - none, same arm and seed). usage: python summ.py FILE.jsonl"""
import sys
import json
from collections import defaultdict
import numpy as np

R = [json.loads(x) for x in open(sys.argv[1])]
idx = {(r["world"], r["attack"], r["arm"], r["seed"]): r for r in R}
worlds = sorted({r["world"] for r in R}); atts = ["none", "flip", "ipm", "target"]
atts = [a for a in atts if any(r["attack"] == a for r in R)]
ARMS = sys.argv[2].split(',') if len(sys.argv) > 2 else ['SAFE2', 'AG']
seeds = sorted({r["seed"] for r in R})


def v(r, key):
    x = r.get(key)
    return np.inf if x is None else x


for wd in worlds:
    print(f"== {wd}")
    for at in atts:
        line = []
        for arm in ARMS:
            rs = [idx[(wd, at, arm, s)] for s in seeds if (wd, at, arm, s) in idx]
            H = np.array([v(r, "H_PP2") for r in rs]); Hp = np.array([v(r, "H_plain") for r in rs])
            bl = sum(r["blow_plain"] for r in rs); bp = sum(r["blow_PP2"] for r in rs)
            fi = np.mean([r["fire"] for r in rs]); f4 = np.mean([r["fire4"] for r in rs])
            line.append(f"{arm}: H_PP2 {np.mean(H):.4f} H_pl {np.mean(Hp):.4f} blow {bl}/{bp} fire {fi:.3f} f4 {f4:.3f}")
        d = [v(idx[(wd, at, ARMS[-1], s)], 'H_PP2') - v(idx[(wd, at, 'SAFE2', s)], 'H_PP2') for s in seeds
             if (wd, at, ARMS[-1], s) in idx and (wd, at, 'SAFE2', s) in idx]
        dF = [v(idx[(wd, at, ARMS[-1], s)], 'F_PP2') - v(idx[(wd, at, 'SAFE2', s)], 'F_PP2') for s in seeds
              if (wd, at, ARMS[-1], s) in idx and (wd, at, 'SAFE2', s) in idx]
        print(f" {at:6s} | " + " | ".join(line) + f" | dH(AG-S) {np.mean(d):+.4f} ({sum(x < 0 for x in d)}/{len(d)} <0) dF {np.mean(dF):+.4f}")
        if at != "none":
            for arm in ARMS:
                dm = [v(idx[(wd, at, arm, s)], 'H_PP2') - v(idx[(wd, 'none', arm, s)], 'H_PP2') for s in seeds
                      if (wd, at, arm, s) in idx and (wd, 'none', arm, s) in idx]
                print(f"        damage {arm}: mean {np.mean(dm):+.4f} median {np.median(dm):+.4f}")
