"""Paired analysis of GPT-2 federated runs (code/results/lm/<tag>_w*.jsonl) against a reference arm, per world.
Usage: .venv-lm/bin/python code/lm/analyze_lm.py TAG [REF]   (TAG may be a comma-separated list of tags)
Cross-entropies are nats/token on each client's held-out blocks (mean of the last 4 evals); lower is better.
"""
import os
import sys
import json
import numpy as np
from scipy import stats

RES = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results", "lm"))
DOMAINS = ["news", "wiki", "dialog", "legal", "code"]
KEYS = [("xent", -1, "F_pi"), ("worst", -1, "worst CE"), ("weak", -1, "weak CE"), ("mixt", -1, "mixt CE"),
        ("acc", 1, "acc"), ("worst_acc", 1, "worst acc"), ("jitter", -1, "jitter")]


def load(tags):
    rows = []
    for tag in tags:
        for f in sorted(os.listdir(RES)):
            if f.startswith(tag + "_w") and f.endswith(".jsonl"):
                rows += [json.loads(line) for line in open(os.path.join(RES, f))]
    return rows


def main(tags, ref="FedNova"):
    rows = load(tags)
    bad = [(r["world"], r["arm"], r["seed"]) for r in rows if not r.get("ok", True)]
    if bad:                                    # pre-registered: a diverged run is a loss for its arm
        print("DIVERGED (count as losses):", bad)
    by = {(r["world"], r["arm"], r["seed"]): r for r in rows if r.get("ok", True)}
    worlds = [w for w in ("X", "H", "S1") if any(k[0] == w for k in by)]
    arms = sorted({k[1] for k in by}, key=lambda a: (a != ref, a))
    for w in worlds:
        seeds = sorted({k[2] for k in by if k[0] == w})
        print(f"\n=== world {w}: seeds {seeds[0]}-{seeds[-1]} ({len(seeds)}) ===")
        print(f"{'arm':10s} {'hp':>10s} " + " ".join(f"{n:>9s}" for _, _, n in KEYS) + "   per-client CE " +
              "/".join(DOMAINS if w != "S1" else ["c0", "c1", "c2", "c3", "c4"]))
        for a in arms:
            R = [by[(w, a, s)] for s in seeds if (w, a, s) in by]
            if not R:
                continue
            print(f"{a:10s} {str(tuple(R[0]['hp'])):>10s} " + " ".join(f"{np.mean([r[k] for r in R]):9.4f}"
                                                                     for k, _, _ in KEYS) +
                  "   [" + ", ".join(f"{x:.3f}" for x in np.mean([r["pc"] for r in R], 0)) + f"]  n={len(R)}")
        b = [by[(w, ref, s)] for s in seeds if (w, ref, s) in by]
        if b:
            print(f"{'(base)':10s} {'':>10s} {np.mean([np.mean(r['base_pc']) for r in b]):9.4f}"
                  f"   [" + ", ".join(f"{x:.3f}" for x in np.mean([r['base_pc'] for r in b], 0)) + "]  pretrained")
        print(f"paired vs {ref}: mean diff ± sd (seeds better / n) [paired t p]")
        for a in arms:
            if a == ref:
                continue
            S = [s for s in seeds if (w, a, s) in by and (w, ref, s) in by]
            if not S:
                continue
            parts = []
            for k, sign, n in KEYS:
                d = np.array([by[(w, a, s)][k] - by[(w, ref, s)][k] for s in S])
                p = stats.ttest_1samp(d, 0).pvalue if len(d) > 2 and d.std() > 0 else np.nan
                parts.append(f"{n} {d.mean():+.4f}±{d.std(ddof=1) if len(d) > 1 else 0:.4f} "
                             f"({int((sign * d > 0).sum())}/{len(d)}) [p {p:.1g}]")
            pcd = np.array([np.array(by[(w, a, s)]["pc"]) - np.array(by[(w, ref, s)]["pc"]) for s in S])
            print(f"  {a:10s} " + "; ".join(parts[:3]))
            print(f"  {'':10s} " + "; ".join(parts[3:]))
            print(f"  {'':10s} per-client CE diff [" + ", ".join(f"{x:+.4f}" for x in pcd.mean(0)) + "]  better in "
                  "[" + ", ".join(f"{int((c < 0).sum())}/{len(S)}" for c in pcd.T) + "]")


if __name__ == "__main__":
    main(sys.argv[1].split(","), *(sys.argv[2:3] or ["FedNova"]))
