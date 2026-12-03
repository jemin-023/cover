"""FedAvg-n vs COVER / FedNova under the uniform metric (headline) and the n-weighted metric FedAvg optimises."""
from common import *
SETS = [("LM1e X seeds 60-69 (older harness, COVER unclipped (0.3,0.5))", "lm1e_w*.jsonl", "X", ["COVER", "FedNova"]),
        ("lm9dev X (used seeds)", "lm9dev_w*.jsonl", "X", ["COVER-rtr2-r0-clip", "COVER-clip", "FedNova-clip"]),
        ("lm9dev H 159", "lm9dev_w*.jsonl", "H", ["COVER-rtr2-r0-clip", "COVER-clip", "FedNova-clip"]),
        ("DC pilot Q 100-102", "dcp_wk210.jsonl", "Q", ["COVER-clip", "FedNova-clip"]),
        ("DC pilot L 100-102", "dcp_wk210.jsonl", "L", ["COVER-clip", "FedNova-clip"])]
for name, pat, w, others in SETS:
    I = index(load(pat))
    seeds = sorted(s for (ww, a, s) in I if ww == w and a == "FedAvg-n")
    print(f"=== {name}: FedAvg-n seeds {seeds}")
    fa = {s: I[(w, "FedAvg-n", s)] for s in seeds}
    for s in seeds:
        r = fa[s]
        g = np.array(r["base_pc"]) - np.array(r["pc"]) if r.get("pc") else None
        print(f"   FedAvg-n seed {s}: xent {F(r):.4f} mixt {F(r,'mixt'):.4f} per-client gain g {np.round(g,3).tolist() if g is not None else None} D1 {strict_blow(r)}")
    for o in others:
        ss = [s for s in seeds if (w, o, s) in I]
        if not ss: continue
        for key in ["xent", "mixt", "worst"]:
            d = [F(I[(w, o, s)], key) - F(fa[s], key) for s in ss]
            print(f"   {o:20s} - FedAvg-n  {key:5s} {desc(d)}")
        for k in range(5):
            d = [I[(w, o, s)]["pc"][k] - fa[s]["pc"][k] for s in ss]
            print(f"      client {k}: mean {np.mean(d):+.4f}  ({sum(x<0 for x in d)}/{len(d)} better)")
