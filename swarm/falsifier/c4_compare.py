"""compare check_C4_mc.jsonl to prover-3's C4_T40_{X,ADV3}.txt (all 4 grid points) -> check_C4_compare.out"""
import json, re, os
H = os.path.dirname(os.path.abspath(__file__))
P = {}
for inst in ("X", "ADV3"):
    for line in open(os.path.join(H, f"../prover-3/C4_T40_{inst}.txt")):
        m = re.match(r"\s+(COVER|top-only|FedVARP-COVER|P&P eps=1.0 gam=[0-9.]+)\s+tuned", line)
        if not m: continue
        arm = m.group(1)
        key = {"COVER": "COVER", "top-only": "top", "FedVARP-COVER": "FedVARP-COVER"}.get(arm)
        g = None
        if key is None:
            key = "PP"; g = float(arm.split("gam=")[1])
        for es, be, v in re.findall(r"\(([0-9.]+), ([0-9.]+)\):([0-9.]+)", line.split("all:")[1]):
            P[(inst, key, g, float(es), float(be))] = float(v)
out = []
mine = {}
for l in open(os.path.join(H, "check_C4_mc.jsonl")):
    r = json.loads(l)
    g = r["gamma"] if r["arm"] == "PP" else None
    mine[(r["inst"], r["arm"], g, r["eta_s"], r["beta"], r["lin"])] = (r["mean"], r["se"])
worst = 0
out.append(f"{'inst':5s} {'arm':14s} {'gam':5s} {'(es,be)':10s} {'prover-3':>9s} {'MC M0-lin':>18s} {'z':>6s} | {'MC exact M0':>18s}")
for k, pv in sorted(P.items(), key=lambda x: str(x[0])):
    inst, arm, g, es, be = k
    if (inst, arm, g, es, be, True) not in mine: continue
    m, se = mine[(inst, arm, g, es, be, True)]
    z = (m - pv) / se; worst = max(worst, abs(z))
    nl = mine.get((inst, arm, g, es, be, False))
    nls = f"{nl[0]:.5f} +- {nl[1]:.5f}" if nl else ""
    out.append(f"{inst:5s} {arm:14s} {str(g):5s} ({es},{be})  {pv:9.5f} {m:9.5f} +- {se:.5f} {z:6.2f} | {nls}")
out.append(f"max |z| = {worst:.2f} over {sum(1 for l in out[1:])} comparisons")
open(os.path.join(H, "check_C4_compare.out"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
