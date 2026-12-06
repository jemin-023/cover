"""D3 (measurement): the two 'pull' definitions on the LM10 rows, and how often the dashboard would flag each client.
pull_abs0 (analyze_lm10.rho): mean_t s_k,t / mean_t (1/n_t) over all valid rounds, a round where k is absent counts s = 0.
pull_rep  (dashboard store.js influence()): sum s_k,t / sum (1/n_t) over the rounds where k reported only.
Also: dnorm^2-weighted cumulative share, outcome gains g_k = base_pc_k - pc_k, and the QX leave-one-out effect of client 0.
Run: py -3 -I b1_influence.py <repo root>"""
import json, glob, os, sys
import numpy as np
root = sys.argv[1]
K, BOUND, FLAG_AFTER = 5, 1.25, 3
rows = []
for f in sorted(glob.glob(os.path.join(root, "code/results/lm/lm10_w*.jsonl"))):
    rows += [json.loads(l) for l in open(f)]
main = [r for r in rows if r.get("exclude") is None and not r["arm"].endswith("+PP2") and r.get("inf")]
loo = {(r["world"], r["arm"], r["seed"]): r for r in rows if r.get("exclude") == 0 and not r["arm"].endswith("+PP2")}
full = {(r["world"], r["arm"], r["seed"]): r for r in main}

def valid(r):
    return [e for e in r["inf"] if e["n_rep"] >= 1 and e["dnorm"] > 0 and any(s is not None for s in e["s"])]

def pulls(r):
    ev = valid(r)
    a0 = np.zeros(K); rep = np.zeros(K); fair_all = np.mean([1 / e["n_rep"] for e in ev])
    fr = np.zeros(K); nrep = np.zeros(K); cum = np.zeros(K); tot = sum(e["dnorm"] ** 2 for e in ev)
    for e in ev:
        for k in range(K):
            s = e["s"][k]
            if s is None:
                continue
            a0[k] += s; rep[k] += s; fr[k] += 1 / e["n_rep"]; nrep[k] += 1; cum[k] += s * e["dnorm"] ** 2
    p_abs0 = (a0 / len(ev)) / fair_all
    p_rep = np.where(nrep > 0, rep / np.maximum(fr, 1e-12), np.nan)
    return p_abs0, p_rep, nrep, cum / tot

print("LM10 rows: main", len(main), " LOO", len(loo))
for world in ("Q", "QX"):
    for arm in ("COVER-rtr2-r0-clip", "FedNova-clip", "FedAvg-n"):
        R = [r for r in main if r["world"] == world and r["arm"] == arm]
        P0, PR, NR, CS, G = [], [], [], [], []
        for r in R:
            a, b, n, c = pulls(r); P0.append(a); PR.append(b); NR.append(n); CS.append(c)
            G.append(np.array(r["base_pc"]) - np.array(r["pc"]))
        P0, PR, NR, CS, G = map(np.array, (P0, PR, NR, CS, G))
        flag = (NR >= FLAG_AFTER) & (PR > BOUND)
        print(f"\n[{world}] {arm}  n={len(R)}")
        print("  pull_abs0 (analysis) mean per client:", np.round(P0.mean(0), 3))
        print("  pull_rep  (dashboard) mean per client:", np.round(np.nanmean(PR, 0), 3))
        print("  rounds reported (mean):              ", np.round(NR.mean(0), 1))
        print("  dashboard flags client (pull_rep > 1.25), % of runs:", np.round(100 * flag.mean(0), 0),
              " runs with any flag:", int(flag.any(1).sum()), "/", len(R))
        f0 = P0 > BOUND
        print("  analysis-definition flag (pull_abs0 > 1.25), % of runs:", np.round(100 * f0.mean(0), 0),
              " runs with any flag:", int(f0.any(1).sum()), "/", len(R), " max_k pull_abs0 per run, mean:", round(float(P0.max(1).mean()), 3))
        print("  cumulative dnorm^2-weighted share:   ", np.round(CS.mean(0), 3))
        print("  outcome gain g_k (nats):             ", np.round(G.mean(0), 3),
              " gain share G_k:", np.round((G / G.sum(1, keepdims=True)).mean(0), 3))
        # does the update-share ranking predict the outcome-gain ranking within a run?
        from scipy.stats import spearmanr
        rs = [spearmanr(CS[i], G[i]).statistic for i in range(len(R))]
        print("  within-run Spearman(cum share, gain) median %.2f" % np.median(rs))
print("\nQX leave-one-out (client 0 removed), seeds 190-199: dF = F(excl) - F(full); vs client-0 cumulative share")
for arm in ("COVER-rtr2-r0-clip", "FedNova-clip", "FedAvg-n"):
    d, cs, rho = [], [], []
    for s in range(190, 200):
        a, b = loo.get(("QX", arm, s)), full.get(("QX", arm, s))
        if a and b:
            d.append(a["xent"] - b["xent"]); cs.append(pulls(b)[3][0]); rho.append(pulls(b)[0][0])
    print(f"  {arm:20s} n={len(d)} dF mean {np.mean(d):+.4f}  client-0 cum share {np.mean(cs):.3f}  pull_abs0 {np.mean(rho):.3f}")
