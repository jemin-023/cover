"""S2: replicate the run_ref schedule in numpy, validate against logged per-client step totals, and test the
'weak >= half of an early round's reporters' blow-up predictor on every COVER-clip (1.0,0.5) T=40 row on disk.
Then list LM9/LM10 fresh seeds (170-209) at risk and round-0 weak-majority frequency (pending fetch)."""
import json, glob, os, numpy as np, sys
from scipy.stats import fisher_exact
sys.path.insert(0, ".")
from sched import schedule, C_RATIO, K
RES = "D:/iitb/code/results/lm/"
print("C_RATIO", C_RATIO)
rows = []
for f in sorted(glob.glob(RES + "*.jsonl")):
    for line in open(f):
        try: r = json.loads(line)
        except Exception: continue
        if not isinstance(r, dict) or "arm" not in r or r.get("T") != 40: continue
        rows.append((os.path.basename(f), r))
# 1) validation of the schedule replica
bad = n = 0
for f, r in rows:
    if "steps" not in r or r["world"] not in ("X", "H", "S1", "Q", "QX", "L"): continue
    arm = r["arm"].split("+")[0]
    base = "COVER" if arm.startswith(("COVER", "EBDFC")) else ("FedAvg-n" if arm == "FedAvg-n" else "FedNova")
    if arm.startswith("COVER-ckpt") or arm in ("top-same", "NoWeak", "full-same"): continue
    st, _ = schedule(r["seed"], 40, r["world"], base)
    n += 1
    if list(st.sum(0)) != list(r["steps"]): bad += 1
print(f"schedule replica: {n - bad}/{n} rows match logged per-client step totals")

def feats(seed, world, early=10):
    st, _ = schedule(seed, 40, world, "COVER")
    out = dict(wm=0, vac=0, r0wm=0, first=None)
    for t in range(early):
        R = np.nonzero(st[t])[0]
        if len(R) == 0: continue
        w = sum(1 for k in R if k >= 3)
        if w >= 1 and 2 * w >= len(R):
            out["wm"] += 1
            out["first"] = t if out["first"] is None else out["first"]
            if t == 0: out["r0wm"] = 1
        if w >= 1 and len(R) <= 2: out["vac"] += 1
    return out

def d1(r):
    if r.get("ok") is False or "hist" not in r: return True
    b = np.mean(r["base_pc"])
    return any(np.mean(c) > b for _, c in r["hist"])
# 2) predictor vs outcome on COVER-clip (1.0, 0.5) rows (plain deployment)
tab = {}
for f, r in rows:
    if r["arm"] != "COVER-clip" or r.get("hp") != [1.0, 0.5] or r.get("deploy", "plain") != "plain": continue
    key = (r["world"], r["seed"], f)
    tab[key] = (r.get("xent", np.inf), d1(r))
print("\nCOVER-clip (1.0,0.5) T=40 rows:", len(tab))
for w in ("X", "H", "S1", "Q", "L"):
    ks = [k for k in tab if k[0] == w]
    if not ks: continue
    xs = np.array([tab[k][0] for k in ks]); med = np.median(xs[np.isfinite(xs)])
    res = []
    for k in ks:
        fe = feats(k[1], w)
        bad = tab[k][1] or tab[k][0] > med + 0.1
        res.append((fe["wm"] > 0, fe["vac"] > 0, bad, k, round(tab[k][0], 3), fe))
    a = np.array([[x[0], x[1], x[2]] for x in res])
    for j, nm in ((0, "weak>=half early (t<10)"), (1, "clip vacuous early (|R|<=2 with weak)")):
        pp = a[a[:, j], 2]; pn = a[~a[:, j], 2]
        p = fisher_exact([[pp.sum(), len(pp) - pp.sum()], [pn.sum(), len(pn) - pn.sum()]], alternative="greater")[1]
        print(f"  {w}: {nm}: bad|flag {pp.sum()}/{len(pp)}   bad|no flag {pn.sum()}/{len(pn)}   Fisher one-sided p {p:.2g}")
    print("     bad runs (seed, file, F, first weak-majority round):", sorted([(x[3][1], x[3][2], x[4], x[5]['first']) for x in res if x[2]]))
# 3) fresh seeds at risk (pending fetch): LM9 170-189 (X,H,Q,L,S1), LM10 190-209 (Q,QX)
print("\nPrediction for fresh seeds (pending fetch): weak>=half in an early round (t<10), and round-0 weak-majority")
for w, seeds in (("X", range(170, 190)), ("L", range(170, 190)), ("QX", range(190, 210))):
    fl = [(s, feats(s, w)) for s in seeds]
    print(f"  {w} {seeds.start}-{seeds.stop - 1}: flagged {[s for s, f in fl if f['wm']]}  round0-weak-majority {[s for s, f in fl if f['r0wm']]}")
# 4) base rates under the GPT-2 law (MC over seeds 10000-19999)
S = range(10000, 14000)
P = np.array([[feats(s, "X")[k] > 0 for k in ("wm", "vac", "r0wm")] for s in S])
print("\nBase rate over 4000 MC seeds (X schedule): P(weak>=half in t<10) %.3f, P(clip vacuous in t<10) %.3f, P(round 0 weak-majority) %.3f" % tuple(P.mean(0)))
# all-round rate: per-round probability that reporters are weak-majority
cnt = tot = 0; v = 0
for s in range(10000, 11000):
    st, _ = schedule(s, 40, "X", "COVER")
    for t in range(40):
        R = np.nonzero(st[t])[0]; w = sum(1 for k in R if k >= 3)
        tot += 1; cnt += (w >= 1 and 2 * w >= len(R)); v += (w >= 1 and len(R) <= 2)
print("per-round P(weak >= half of reporters) %.3f ; P(clip vacuous) %.3f" % (cnt / tot, v / tot))
