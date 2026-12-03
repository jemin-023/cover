"""D1: stability metrics on LM9 rows (preregistered campaign, seeds 170-189), plain vs PP2 deployment. Post-hoc, descriptive.
D1 flag = any eval mark above the untrained loss or non-finite (as analyze_lm9); D2 = F > arm/world median + 0.08.
Also: tail = max F - median F; IQR; worst-client CE spread."""
import json, glob, os, sys, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lm9_res")
rows = [json.loads(l) for f in sorted(glob.glob(os.path.join(R, "lm9_w*.jsonl"))) for l in open(f)]
def d1(x):
    base = float(np.dot(x["base_pc"], [0.2]*5)) if x.get("base_pc") else None
    ok = np.isfinite(x["xent"])
    if not ok: return True
    if base is None or not x["hist"]: return False
    return any(float(np.mean(h[1])) > base for h in x["hist"])
for w in ("X", "H", "L", "S1"):
    for a in ("COVER-rtr2-r0-clip", "COVER-tr2-clip", "FedNova-clip", "FedAvg-n"):
        for dep in ("", "+PP2"):
            xs = [x for x in rows if x["world"] == w and x["arm"] == a + dep]
            F = np.array([x["xent"] for x in xs]); med = np.median(F)
            nd1 = sum(d1(x) for x in xs) if dep == "" else float("nan")
            nd2 = int((F > med + 0.08).sum())
            q1, q3 = np.percentile(F, [25, 75])
            print(f"{w:2s} {a+dep:24s} n={len(F):2d} medF={med:.4f} D2={nd2} tail(max-med)={F.max()-med:.4f} IQR={q3-q1:.4f} worst_mean={np.mean([x['worst'] for x in xs]):.3f}")
