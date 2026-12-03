"""LM10 outcome metric G_0 = g_0 / sum_k g_k (g_k = base_pc_k - pc_k): how stable is it on existing FedAvg-n / COVER rows?"""
from common import *
for name, pat, w, arms in [("LM1e X 60-69", "lm1e_w*.jsonl", "X", ["FedAvg-n", "COVER", "FedNova"]),
                           ("lm9dev X", "lm9dev_w*.jsonl", "X", ["FedAvg-n", "COVER-rtr2-r0-clip", "FedNova-clip"]),
                           ("DC pilot L", "dcp_wk210.jsonl", "L", ["FedAvg-n", "COVER-clip", "FedNova-clip"]),
                           ("DC pilot Q", "dcp_wk210.jsonl", "Q", ["FedAvg-n", "COVER-clip", "FedNova-clip"])]:
    I = index(load(pat))
    for a in arms:
        rr = [I[k] for k in sorted(I) if k[0] == w and k[1] == a]
        G, S = [], []
        for r in rr:
            g = np.array(r["base_pc"]) - np.array(r["pc"]); S.append(g.sum()); G.append(g[0] / g.sum())
        print(f"{name:13s} {a:20s} n={len(rr):2d} sum_g {np.round(S,3).tolist()}\n{'':35s} G_0 per run {np.round(G,3).tolist()}  mean-of-ratios {np.mean(G):.3f}  ratio-of-means {np.mean([np.array(r['base_pc'])[0]-r['pc'][0] for r in rr])/np.mean(S):.3f}")
