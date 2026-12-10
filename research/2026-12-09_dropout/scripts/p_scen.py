"""Dropout scenarios on the toy (PHASE1.md section 4), predictions P1-P7 written before this run. [toy only]
Setting as R3 (p3_dropout.py): shared 2, low_all 1, lr0 0.3, noise 0.3; server steps as deployed on GPT-2 in X:
SAFE2 (1.0, 0.5), TOP = FedNova-clip (0.3, 0.5), FEDAVG = FedAvg-n (1.0, 0.0). Fresh toy seeds 2400-2499.
Columns (paired against the same seed's no-event run, same arm):
  expl   runs with a per-round F above 2 x F(x0) or non-finite (R3's "explosive")
  D1     runs with an eval mark above F(x0) (LM9's D1, toy analogue)
  dF     median / q90 relative change of final F
  surv   median / q90 relative change of the mean loss of clients present at the end (survivors)
  gone   median relative change of the departed clients' own loss
  spike  median / q90 of max over rounds >= 15 of (F_event - F_none) / F_none at the same round
  cap    SAFE2: mean number of trust-region caps in rounds >= 15 (no-event run in brackets)
  vsFA   paired final F against FedAvg-n in the same scenario: wins / n
Usage: py -3 -I p_scen.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dtoy import ftoy
from dtoy import run, window, K

KW = dict(lr0=0.3, noise=0.3)
SEEDS = range(2400, 2500)
T = 40
SCEN = {
    "none": dict(),
    "S3 strong 0-2 absent r15-17": dict(absent=window(T, 15, 3, [0, 1, 2])),
    "S8 strong 0-2 absent r15-22": dict(absent=window(T, 15, 8, [0, 1, 2])),
    "D0 client 0 leaves r15": dict(absent=window(T, 15, 25, [0]), gone=[0]),
    "D4 client 4 leaves r15 (=L)": dict(absent=window(T, 15, 25, [4]), gone=[4]),
    "DM clients 0-2 leave r15": dict(absent=window(T, 15, 25, [0, 1, 2]), gone=[0, 1, 2]),
    "RJ client 0 absent r15-24": dict(absent=window(T, 15, 10, [0]), rejoin=25),
    "CH churn av .5 crash .3": dict(av=[.5] * 5, md=[.3] * 5),
}
ARMS = {"SAFE2": (1.0, 0.5), "TOP": (0.3, 0.5), "FEDAVG": (1.0, 0.0)}
W = {s: ftoy.make_world(s, shared=2.0, low_all=1.0) for s in SEEDS}
base = {a: [run(W[s], a, s, hp=hp, **KW) for s in SEEDS] for a, hp in ARMS.items()}


def q(x, p):
    x = np.asarray(x)[np.isfinite(x)]
    return np.quantile(x, p) if len(x) else np.nan


for name, sc in SCEN.items():
    kw = {k: v for k, v in sc.items() if k in ("absent", "av", "md")}
    gone = sc.get("gone", [])
    surv = [k for k in range(K) if k not in gone]
    res = {a: [run(W[s], a, s, hp=hp, **kw, **KW) for s in SEEDS] for a, hp in ARMS.items()}
    print(f"== {name}", flush=True)
    for a in ARMS:
        R, B = res[a], base[a]
        expl = sum((not np.isfinite(r["Fmax"])) or r["Fmax"] > 2 * r["F0"] for r in R)
        d1 = sum(r["blow"] for r in R)
        dF = [(r["F"] - b["F"]) / b["F"] for r, b in zip(R, B)]
        sv = [(r["pc"][surv].mean() - b["pc"][surv].mean()) / b["pc"][surv].mean() for r, b in zip(R, B)]
        gn = [(r["pc"][gone].mean() - b["pc"][gone].mean()) / b["pc"][gone].mean() for r, b in zip(R, B)] if gone else []
        n = min(len(r["trF"]) for r in R)
        sp = [np.max((r["trF"][15:] - b["trF"][15:len(r["trF"])]) / b["trF"][15:len(r["trF"])]) if len(r["trF"]) > 15
              else np.inf for r, b in zip(R, B)]
        line = (f"   {a:6s} expl {expl:3d} D1 {d1:3d} dF {q(dF, .5):+7.1%} / {q(dF, .9):+7.1%}  surv {q(sv, .5):+7.1%} / "
                f"{q(sv, .9):+7.1%}  spike {q(sp, .5):+7.1%} / {q(sp, .9):+7.1%}")
        if gone:
            line += f"  gone {q(gn, .5):+7.1%}"
        if a == "SAFE2":
            cap = np.mean([r["cap"][15:].sum() for r in R])
            cap0 = np.mean([b["cap"][15:].sum() for b in B])
            line += f"  cap {cap:.2f} ({cap0:.2f})"
        if "rejoin" in sc:
            t1 = sc["rejoin"]
            rec = []
            for r, b in zip(R, B):
                ok = r["trF"][t1:] <= 1.05 * b["trF"][t1:]
                bad = np.where(~ok)[0]
                rec.append(0 if len(bad) == 0 else int(bad[-1]) + 1)
            line += f"  recover(<=5%) med {np.median(rec):.0f} q90 {np.quantile(rec, .9):.0f} rounds"
            if a == "SAFE2":
                line += f"  cap@return {np.mean([r['cap'][t1] for r in R]):.0%} cap r{t1}-{t1+2} {np.mean([r['cap'][t1:t1+3].any() for r in R]):.0%}"
        if a != "FEDAVG":
            fa = res["FEDAVG"]
            wins = sum(r["F"] < f["F"] for r, f in zip(R, fa))
            line += f"  vsFA {wins}/{len(R)}"
        print(line, flush=True)
    if name.startswith("S8") or name.startswith("DM"):
        nr = np.mean([r["nrep"][15:23] for r in res["SAFE2"]], 0)
        one = np.mean([(r["nrep"][15:23] <= 1).mean() for r in res["SAFE2"]])
        print(f"   reporters per round r15-22 (SAFE2): {np.round(nr, 2).tolist()}  share of rounds with <= 1 reporter {one:.0%}")
