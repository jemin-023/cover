"""analyze_dq2.py - GPT-2 direction-#2 laptop results (2026-11-27, dev / exploratory, NOT confirmatory):
dcpL pilot (Q, capped DQ arms, seeds 100-102) and the self-report attack check (dq2hon + dq2att_*, seeds 100-101).
usage: .venv-lm/bin/python code/lm/analyze_dq2.py > code/results/lm/dq2/dq2_analysis.txt"""
import os, glob, json
import numpy as np
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "lm")
rows = []
for f in glob.glob(os.path.join(RES, "dcpL_w*.jsonl")) + glob.glob(os.path.join(RES, "dq2*_w*.jsonl")):
    tag = os.path.basename(f).split("_wL")[0]
    for line in open(f):
        r = json.loads(line); r["tag"] = tag; rows.append(r)
print("plain / PP2 test xent (uniform mean over clients, last 4 evals), T=40, hp (1.0, 0.5); attack check in world Q")
print("\n== dcpL pilot (honest)")
for r in sorted(rows, key=lambda r: (r["world"], r["arm"], r["seed"])):
    if r["tag"] == "dcpL" and r.get("deploy") == "plain":
        print(f"  {r["world"]:2s} {r["arm"]:34s} seed {r["seed"]}  plain {r['xent']:.4f}  worst {r['worst']:.4f}  wmax(last) {r['dc']['wmax'][-1] if r['dc'].get('wmax') else '-'}")
hon = {}
for r in rows:
    if r.get("deploy") == "plain" and r["tag"] in ("dq2hon", "dcpL"):
        hon[(r["world"], r["arm"], r["seed"])] = r
print("\n== attack check: honest-client xent (mean over k != attacker) attacked - honest, same arm and seed")
for att in ("nslie0", "nslie3", "nslie4", "nlie3", "nlie4"):
    a = int(att[-1])
    for arm in ("EBDFC-k0.4-dq-tz-clip", "EBDFC-k0.4-dq-tz-cap2-shat-clip"):
        ds, out = [], []
        for r in rows:
            if r["tag"] == f"dq2att_{att}" and r["arm"] == arm and r.get("deploy") == "plain" and (r["world"], arm, r["seed"]) in hon:
                h = hon[(r["world"], arm, r["seed"])]
                d = np.mean([x for k, x in enumerate(r["pc"]) if k != a]) - np.mean([x for k, x in enumerate(h["pc"]) if k != a])
                ds.append(d); out.append(f"s{r['seed']} {d:+.4f} (wmax {max(r['dc']['wmax']):.2f})")
        if ds:
            print(f"  {att:7s} {arm:34s} mean {np.mean(ds):+.4f}   " + "; ".join(out))
