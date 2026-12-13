"""analyze_sa_gpt2.py - frozen analysis of prereg_sa_gpt2.md (D10 GPT-2). usage: python analyze_sa_gpt2.py ROWS.jsonl [ROWS2.jsonl ...]
Rows = code/lm/d10_run.py rows (tag d10). Primary rules G1-G7 exactly as in the prereg; G8 descriptive (two-sided)."""
import json
import os
import sys
import numpy as np
from scipy import stats

SEEDS = set(range(341, 361)) if os.environ.get("D10_DRYRUN") != "1" else {100, 101}   # dry-run rows: dev seeds
rows = [json.loads(l) for f in sys.argv[1:] for l in open(f) if l.strip()]
P = {}
for r in rows:
    if r["arm"].endswith("+PP2") or r.get("world") != "X" or r["seed"] not in SEEDS:
        continue
    P.setdefault(r["arm"], {})[r["seed"]] = r
C, N, S = (P.get(a, {}) for a in ("COVER-rtr2-r0-clip", "FedAvg-n", "COVER-SA"))
print(f"rows: COVER {len(C)}, FedAvg-n {len(N)}, COVER-SA {len(S)} (fresh seeds 341-360)")
ok = lambda r: r.get("ok", True) and np.isfinite(r["xent"])
K = 5


def auc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0:
        return np.nan
    return float(stats.mannwhitneyu(pos, neg, alternative="two-sided").statistic / (len(pos) * len(neg)))


def tpr_at(pos, neg, fpr):
    thr = np.quantile(neg, 1 - fpr)
    return float(np.mean(np.asarray(pos) > thr))


def d_metrics(r):
    D = [d for d in r["att"]["D"] if d is not None]
    pc = [int(np.argmax(v) == int(k)) for d in D for k, v in d["pc"].items()]
    ag = [int(np.argmax(d["agg"]) == int(k)) for d in D for k in d["R"]]
    A = np.array([d["agg"] for d in D])
    pres = np.array([[k in d["R"] for k in range(K)] for d in D])
    diff = {}
    for k in range(1, K):
        if pres[:, k].all() or (~pres[:, k]).all():
            continue
        sc = A[pres[:, k]].mean(0) - A[~pres[:, k]].mean(0)
        diff[k] = int(np.argmax(sc) == k)
    cells = np.array(r["att"]["cells"])
    single = float(np.sum(cells == 1) / max(np.sum(cells >= 1), 1))
    return np.mean(pc), np.mean(ag), diff, single


def u_metrics(r):
    """per client: batch AUC per view (mean over attacked rounds), shard scores per view (mean over rounds, per candidate)"""
    out = {}
    for k in range(K):
        us = [u["cl"][str(k)] for u in r["att"]["U"] if str(k) in u["cl"]]
        if not us:
            continue
        o = {}
        for v in ("pc", "agg"):
            o["b_" + v] = np.nanmean([auc(u["bat"][v], u["non"][v]) for u in us])
            o["mem_" + v] = np.mean([u["mem"][v] for u in us], 0)
            o["non_" + v] = np.mean([u["non"][v] for u in us], 0)
            o["sh_" + v] = auc(o["mem_" + v], o["non_" + v])
            o["bat_" + v] = np.concatenate([u["bat"][v] for u in us])
            o["nonall_" + v] = np.concatenate([u["non"][v] for u in us])
        out[k] = o
    return out


def g_metrics(r):
    g = r["att"]["G"]
    return [auc(np.array(g[str(k)]["mem_0"]) - np.array(g[str(k)]["mem_T"]),
                np.array(g[str(k)]["non_0"]) - np.array(g[str(k)]["non_T"])) for k in range(K)]


res = {}
# G1 utility of COVER-SA (paired by seed; A differs, so pairing is through seeds only)
ps = sorted(s for s in SEEDS if s in C and s in S and ok(C[s]) and ok(S[s]))
d = np.array([S[s]["xent"] - C[s]["xent"] for s in ps])
bad_sa = [s for s in SEEDS if s in S and not ok(S[s])]          # prereg: a failed (non-finite) COVER-SA run fails G1
if bad_sa:
    print(f"G1: COVER-SA runs that failed on seeds {bad_sa} -> G1 FAIL")
if len(d) >= 2:
    ub = d.mean() + stats.t.ppf(0.95, len(d) - 1) * d.std(ddof=1) / np.sqrt(len(d))
    res["G1"] = len(d) >= 10 and ub <= 0.02 and not bad_sa
    print(f"G1 COVER-SA - COVER mean F_pi {d.mean():+.4f} nats (n {len(d)}), one-sided 95% upper bound {ub:+.4f} <= 0.02 -> "
          f"{'PASS' if res['G1'] else 'FAIL'};  PP2 rows not used; worst-client diff "
          f"{np.mean([S[s]['worst'] - C[s]['worst'] for s in ps]):+.4f}")
else:
    res["G1"] = False
    print(f"G1 COVER-SA - COVER: only {len(d)} paired seeds -> FAIL")
ov = [np.mean(S[s]["sa"]["overlap"]) for s in S]
dev = max([S[s]["sa"]["dev"] for s in S] or [np.nan])
res["G2"] = len(S) >= 10 and dev <= 1e-9
print(f"G2 bisection order statistics vs exact, max rel dev {dev:.1e} <= 1e-9 over {len(S)} runs -> {'PASS' if res['G2'] else 'FAIL'};"
      f" range-finder subspace overlap mean {np.mean(ov) if ov else np.nan:.4f} (min run {np.min(ov) if ov else np.nan:.4f}); "
      f"count queries per run {np.mean([S[s]['sa']['q'] for s in S]) if S else np.nan:.0f}")
cs = sorted(s for s in C if ok(C[s]) and "att" in C[s])
ns = sorted(s for s in N if ok(N[s]) and "att" in N[s])
DM = {s: d_metrics(C[s]) for s in cs}
dpc = np.array([DM[s][0] for s in cs]); dag = np.array([DM[s][1] for s in cs])
res["G3"] = len(cs) >= 10 and dpc.mean() >= 0.9
print(f"G3 per-client view domain inference (COVER) {dpc.mean():.3f} >= 0.90 (n {len(cs)}) -> {'PASS' if res['G3'] else 'FAIL'}")
res["G4"] = len(cs) >= 10 and dag.mean() <= 0.40 and (dpc - dag).mean() >= 0.40
print(f"G4 single-round SecAgg attribution {dag.mean():.3f} <= 0.40 and drop {(dpc - dag).mean():.3f} >= 0.40 -> {'PASS' if res['G4'] else 'FAIL'}")
dd = [v for s in cs for v in DM[s][2].values()]
res["G5"] = len(dd) >= 20 and np.mean(dd) >= 0.70
print(f"G5 cross-round differencing on the SecAgg sums {np.mean(dd) if dd else np.nan:.3f} >= 0.70 over {len(dd)} (client, seed) pairs "
      f"-> {'PASS' if res['G5'] else 'FAIL'}")
UM = {s: u_metrics(C[s]) for s in cs}
for k in (3, 4):
    a = np.array([UM[s][k]["b_pc"] - UM[s][k]["b_agg"] for s in cs if k in UM[s]])
    t = stats.ttest_1samp(a, 0.0, alternative="greater") if len(a) >= 2 else None
    res[f"G6c{k}"] = t is not None and len(a) >= 10 and a.mean() > 0 and t.pvalue < 0.05
    print(f"G6 client {k} batch-membership AUC per-client {np.mean([UM[s][k]['b_pc'] for s in cs if k in UM[s]]):.3f} vs SecAgg "
          f"{np.mean([UM[s][k]['b_agg'] for s in cs if k in UM[s]]):.3f}: paired diff {a.mean():+.4f}, one-sided p "
          f"{t.pvalue if t else np.nan:.2g} -> {'PASS' if res[f'G6c{k}'] else 'FAIL'}")
gC = np.array([g_metrics(C[s]) for s in cs])
res["G7"] = len(cs) >= 10 and float(np.nanmax(gC.mean(0))) <= 0.60
print(f"G7 global-model MIA (base-calibrated loss) AUC per client, COVER {np.round(gC.mean(0), 3).tolist()}: max <= 0.60 -> "
      f"{'PASS' if res['G7'] else 'FAIL'}")
print("ALL PRIMARY PASS" if res and all(res.values()) else "NOT ALL PASS: " + ", ".join(k for k, v in res.items() if not v))

print("\nG8 descriptive (two-sided). COVER vs FedAvg-n, paired over seeds both have:")
both = sorted(set(cs) & set(ns))
DN = {s: d_metrics(N[s]) for s in ns}
UN = {s: u_metrics(N[s]) for s in ns}
gN = {s: g_metrics(N[s]) for s in ns}
print(f"  F_pi COVER {np.mean([C[s]['xent'] for s in both]):.4f}  FedAvg-n {np.mean([N[s]['xent'] for s in both]):.4f}")
for name, i in (("D-client", 0), ("D-agg", 1), ("single-reporter cells", 3)):
    a = np.array([DM[s][i] for s in both]); b = np.array([DN[s][i] for s in both])
    print(f"  {name:22s} COVER {a.mean():.3f}  FedAvg-n {b.mean():.3f}  p {stats.ttest_rel(a, b).pvalue if len(both) > 1 else np.nan:.2g}")
ddn = [v for s in ns for v in DN[s][2].values()]
print(f"  D-diff                 COVER {np.mean(dd) if dd else np.nan:.3f}  FedAvg-n {np.mean(ddn) if ddn else np.nan:.3f}")
for k in range(K):
    for key in ("b_pc", "b_agg", "sh_pc", "sh_agg"):
        a = np.array([UM[s][k][key] for s in both if k in UM[s] and k in UN[s]])
        b = np.array([UN[s][k][key] for s in both if k in UM[s] and k in UN[s]])
        p = stats.ttest_rel(a, b, nan_policy="omit").pvalue if len(a) > 1 else np.nan
        print(f"  client {k} {key:7s} COVER {np.nanmean(a):.3f}  FedAvg-n {np.nanmean(b):.3f}  p {p:.2g}")
    a = np.array([g_metrics(C[s])[k] for s in both]); b = np.array([gN[s][k] for s in both])
    print(f"  client {k} G-MIA   COVER {a.mean():.3f}  FedAvg-n {b.mean():.3f}  p {stats.ttest_rel(a, b).pvalue if len(both) > 1 else np.nan:.2g}")
print("\nPooled TPR at low FPR (batch members vs same-domain non-members; scores z-normalised per seed/client/view by the non-members):")
for arm, U in (("COVER", UM), ("FedAvg-n", UN)):
    for k in range(K):
        for v in ("pc", "agg"):
            pos, neg = [], []
            for s in U:
                if k not in U[s]:
                    continue
                nn = U[s][k]["nonall_" + v]
                mu, sd = nn.mean(), nn.std() + 1e-12
                pos += list((U[s][k]["bat_" + v] - mu) / sd); neg += list((nn - mu) / sd)
            if pos:
                print(f"  {arm:8s} client {k} {v:3s}: AUC {auc(pos, neg):.3f}  TPR@1%FPR {tpr_at(pos, neg, 0.01):.3f}  TPR@10%FPR "
                      f"{tpr_at(pos, neg, 0.10):.3f}  (n+ {len(pos)}, n- {len(neg)})")
print("\nS: init-sketch membership (8 sketch sequences vs 24 same-domain non-members per client), COVER runs, AUC mean over seeds:")
for v in ("pc", "agg", "pcrf", "aggrf"):
    a = []
    for s in cs:
        Sx = C[s]["att"].get("S")
        if not Sx:
            continue
        a.append([auc(Sx[str(k)][v][:Sx[str(k)]["n_mem"]], Sx[str(k)][v][Sx[str(k)]["n_mem"]:]) for k in range(K)])
    if a:
        print(f"  {v:6s} {np.round(np.nanmean(a, 0), 3).tolist()}  (n {len(a)})")
