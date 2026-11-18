"""exact-M0 grid table from check_C4_mc.jsonl (lin=false rows) -> check_C4_m0_grid.out"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
Nmin = int(sys.argv[1]) if len(sys.argv) > 1 else 0
rows = [json.loads(l) for l in open(os.path.join(H, "check_C4_mc.jsonl"))]
rows = [r for r in rows if not r["lin"] and r["N"] >= Nmin]
out = []
arms = [("COVER", None), ("top", None), ("FedVARP-COVER", None), ("PP", 0.25), ("PP", 0.5)]
best = {}
for inst in ("X", "ADV3"):
    for arm, g in arms:
        R = {}
        for r in rows:
            if r["inst"] == inst and r["arm"] == arm and (g is None or r["gamma"] == g):
                k = (r["eta_s"], r["beta"])
                if k not in R or r["N"] > R[k]["N"]:
                    R[k] = r
        if not R: continue
        name = f"{inst} {arm}{'' if g is None else ' gam=' + str(g)}"
        out.append(name)
        for be in sorted({k[1] for k in R}):
            ks = sorted(k for k in R if k[1] == be)
            out.append(f"   beta={be}: " + "  ".join(f"{k[0]}:{R[k]['mean']:.5f}({R[k]['se']:.5f},N{R[k]['N']//1000}k)" for k in ks))
        kb = min(R, key=lambda k: R[k]["mean"])
        ks = sorted(k for k in R if k[1] == kb[1])
        edge = kb[0] in (ks[0][0], ks[-1][0])
        best[name] = (R[kb]["mean"], R[kb]["se"], kb, edge)
        out.append(f"   BEST {R[kb]['mean']:.5f} +- {R[kb]['se']:.5f} at {kb} eff step {kb[0]/(1-kb[1]):.4f} {'EDGE' if edge else 'interior'}")
out.append("SUMMARY")
for n, (m, s, k, e) in best.items():
    out.append(f"  {n:24s} {m:.5f} +- {s:.5f} at {k} {'EDGE' if e else ''}")
open(os.path.join(H, "check_C4_m0_grid.out"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
