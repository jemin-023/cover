"""rules_sa.py - preregistered rules of prereg_sa_smallnet.md (D10 COVER-SA, small net). usage: python rules_sa.py ROWS.jsonl
Applies H1-H5 exactly as written in the prereg; H6 descriptive. Prints one line per rule with PASS/FAIL and the numbers."""
import json
import sys
import numpy as np
from scipy import stats

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
by = {}
for r in rows:
    by.setdefault(r["arm"], {})[r["seed"]] = r
seeds = sorted(set(by.get("SAFE2", {})) & set(by.get("SA", {})) & set(by.get("FEDAVG", {})))
print(f"seeds with all three arms: {len(seeds)} ({seeds[0] if seeds else '-'}..{seeds[-1] if seeds else '-'})")
nz = lambda v: np.nan if v is None else v
res = {}

# H1 exactness
dF = [abs(by["SA"][s]["F"] - by["SAFE2"][s]["F"]) if (by["SA"][s]["F"] is not None and by["SAFE2"][s]["F"] is not None) else
      (0.0 if by["SA"][s]["F"] is None and by["SAFE2"][s]["F"] is None else np.inf) for s in seeds]
blow_eq = all(by["SA"][s]["blow"] == by["SAFE2"][s]["blow"] for s in seeds)
res["H1"] = max(dF) <= 1e-9 and blow_eq
print(f"H1 COVER-SA == COVER (max |dF| <= 1e-9, blow-ups equal): max |dF| {max(dF):.2e}, blow-ups equal {blow_eq}, "
      f"max order-statistic rel dev {max(by['SA'][s]['sa_dev'] for s in seeds):.1e} -> {'PASS' if res['H1'] else 'FAIL'}")

fin = [s for s in seeds if by["SAFE2"][s]["F"] is not None and by["SA"][s]["F"] is not None and "Dpc" in by["SA"][s]]
dpc = np.array([by["SAFE2"][s]["Dpc"] for s in fin])
dagg = np.array([by["SA"][s]["Dagg"] for s in fin])
res["H2"] = dpc.mean() >= 0.75
print(f"H2 per-client view domain inference (SAFE2) mean >= 0.75: {dpc.mean():.3f} (n {len(fin)}) -> {'PASS' if res['H2'] else 'FAIL'}")
res["H3"] = dagg.mean() <= 0.35 and (dpc - dagg).mean() >= 0.40
print(f"H3 single-round SecAgg view (SA) mean <= 0.35 and mean(Dpc - Dagg) >= 0.40: Dagg {dagg.mean():.3f}, "
      f"diff {(dpc - dagg).mean():.3f} -> {'PASS' if res['H3'] else 'FAIL'}")
dd = np.array([nz(x) for s in fin for x in by["SA"][s]["Ddiff"]], float)
dd = dd[np.isfinite(dd)]
res["H4"] = dd.mean() >= 0.70
print(f"H4 cross-round differencing on the SecAgg sums (SA) accuracy >= 0.70 (chance 0.2): {dd.mean():.3f} over {len(dd)} "
      f"(client, seed) pairs -> {'PASS' if res['H4'] else 'FAIL'}")
w = lambda r, key: np.nanmean([nz(r[key][k]) for k in (3, 4)])
d5 = np.array([w(by["SAFE2"][s], "Ub_pc") - w(by["SA"][s], "Ub_agg") for s in fin])
t5 = stats.ttest_1samp(d5, 0.0, alternative="greater")
res["H5"] = d5.mean() > 0 and t5.pvalue < 0.05
print(f"H5 batch-level membership AUC, weak clients 3-4: per-client view {np.mean([w(by['SAFE2'][s], 'Ub_pc') for s in fin]):.3f} vs "
      f"SecAgg view {np.mean([w(by['SA'][s], 'Ub_agg') for s in fin]):.3f}; paired mean diff {d5.mean():.4f}, one-sided t p {t5.pvalue:.2g} "
      f"-> {'PASS' if res['H5'] else 'FAIL'}")
print("H6 (descriptive, COVER = SAFE2 vs FedAvg-n, mean over seeds; two-sided paired t p):")
for key in ("F", "Dpc", "Dagg", "single"):
    a = np.array([nz(by["SAFE2"][s][key]) for s in fin], float)
    b = np.array([nz(by["FEDAVG"][s][key]) for s in fin], float)
    print(f"   {key:7s} COVER {np.nanmean(a):.4f}  FedAvg-n {np.nanmean(b):.4f}  p {stats.ttest_rel(a, b, nan_policy='omit').pvalue:.2g}")
for key in ("Ush_pc", "Ush_agg", "Ub_pc", "Ub_agg", "G"):
    a = np.array([[nz(x) for x in by["SAFE2"][s][key]] for s in fin], float)
    b = np.array([[nz(x) for x in by["FEDAVG"][s][key]] for s in fin], float)
    print(f"   {key:8s} COVER {np.round(np.nanmean(a, 0), 3).tolist()}  FedAvg-n {np.round(np.nanmean(b, 0), 3).tolist()}")
ddf = np.array([nz(x) for s in fin for x in by["FEDAVG"][s]["Ddiff"]], float)
print(f"   Ddiff   COVER-SA {dd.mean():.3f}  FedAvg-n {np.nanmean(ddf):.3f}")
print("ALL PRIMARY (H1-H5) PASS" if all(res.values()) else "NOT ALL PASS: " + ", ".join(k for k, v in res.items() if not v))
