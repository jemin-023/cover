"""analyze_dr1.py - DR1 reading rules (research/2026-12-09_dropout/prereg_dr1.md). Written before any DR1 row existed.
Usage: py -3 -I analyze_dr1.py <dir with dr1_w*.jsonl> [more dirs]   (numpy only)
"""
import sys, glob, json, os
import numpy as np

SAFE2, PM, FN, FA = "COVER-rtr2-r0-clip", "COVER-rtr2-r0-clip~pm", "FedNova-clip", "FedAvg-n"
ARMS = [SAFE2, PM, FN, FA]
SHORT = {SAFE2: "SAFE2", PM: "SAFE2~pm", FN: "FedNova-clip", FA: "FedAvg-n"}
SCEN = ["X", "X~CH", "X~DM", "X~S8", "X~D0", "X~RJ"]
GONE = {"X~D0": [0], "X~DM": [0, 1, 2]}
EXPECT_SEEDS = [600, 601, 602, 603]

rows = {}
for d in sys.argv[1:]:
    for f in sorted(glob.glob(os.path.join(d, "dr1_w*.jsonl"))):
        for line in open(f):
            r = json.loads(line)
            dep = "PP2" if r["arm"].endswith("+PP2") else "plain"
            rows[(r["world"], r["arm"].removesuffix("+PP2"), r["seed"], dep)] = r
seeds = sorted({k[2] for k in rows})
print(f"rows {len(rows)}; seeds {seeds}; expected {EXPECT_SEEDS}")


def get(w, a, s, dep):
    return rows.get((w, a, s, dep))


def F(r):
    return float("inf") if r is None or not r.get("ok", True) else r["xent"]


def d1(r):
    if r is None or not r.get("ok", True) or not np.isfinite(r["xent"]):
        return True
    base = float(np.mean(r["base_pc"]))
    return any(float(np.mean(c)) > base for _, c in r["hist"])


def tr(r):
    return None if r is None or "trace" not in r else np.array(r["trace"]).mean(1)


def fmt(xs):
    xs = [x for x in xs if np.isfinite(x)]
    return f"{np.mean(xs):+.4f} [{', '.join(f'{x:+.3f}' for x in xs)}]" if xs else "n/a"


# ---- completeness and mask sanity
for w in SCEN:
    for a in ARMS:
        miss = [s for s in EXPECT_SEEDS if get(w, a, s, "plain") is None]
        if miss:
            print(f"MISSING {w} {SHORT[a]} seeds {miss}")
for s in seeds:
    for a in ARMS:
        r = get("X~DM", a, s, "plain")
        if r is not None and len(r.get("nrep", [])) == 40 and max(r["nrep"][15:]) > 2:
            print(f"MASK ERROR X~DM {a} {s}: nrep {r['nrep'][15:]}")
        r = get("X~S8", a, s, "plain")
        if r is not None and len(r.get("nrep", [])) == 40 and max(r["nrep"][15:23]) > 2:
            print(f"MASK ERROR X~S8 {a} {s}")

# ---- per scenario tables
summary = {}
for w in SCEN:
    print(f"\n=== {w}")
    for a in ARMS:
        for dep in ("plain", "PP2"):
            R = [get(w, a, s, dep) for s in seeds]
            B = [get("X", a, s, dep) for s in seeds]
            nd1 = sum(d1(r) for r in R if r is not None)
            Fs = [F(r) for r in R]
            dF = [F(r) - F(b) for r, b in zip(R, B)] if w != "X" else []
            line = f"  {SHORT[a]:13s} {dep:5s} D1 {nd1}/{sum(r is not None for r in R)}  F {fmt(Fs)}"
            if w != "X":
                line += f"  dF {fmt(dF)}"
                surv = [k for k in range(5) if k not in GONE.get(w, [])]
                sv = [float(np.mean(np.array(r['pc'])[surv]) - np.mean(np.array(b['pc'])[surv]))
                      for r, b in zip(R, B) if r is not None and b is not None and r.get("ok", True) and b.get("ok", True)]
                line += f"  surv {fmt(sv)}"
                if w in GONE:
                    gn = [float(np.mean(np.array(r['pc'])[GONE[w]]) - np.mean(np.array(b['pc'])[GONE[w]]))
                          for r, b in zip(R, B) if r is not None and b is not None and r.get("ok", True) and b.get("ok", True)]
                    line += f"  gone {fmt(gn)}"
                if dep == "plain":
                    sp = []
                    for r, b in zip(R, B):
                        te, tb = tr(r), tr(b)
                        if te is not None and tb is not None and len(te) == len(tb) == 40:
                            sp.append(float(np.max(te[15:] - tb[15:])))
                    line += f"  spike {fmt(sp)}"
            summary[(w, a, dep)] = dict(d1=nd1, F=Fs, dF=dF)
            print(line)
    for dep in ("PP2", "plain"):
        for b in (FN, FA, SAFE2):
            for a in ([SAFE2, PM] if b != SAFE2 else [PM]):
                g = [F(get(w, a, s, dep)) - F(get(w, b, s, dep)) for s in seeds]
                wins = sum(x < 0 for x in g if np.isfinite(x))
                print(f"  gap {SHORT[a]} - {SHORT[b]} ({dep}): {fmt(g)}  wins {wins}/{len(seeds)}")
                summary[(w, a, b, dep)] = dict(gap=g, wins=wins)

# ---- rejoin diagnostics
print("\n=== X~RJ rejoin (client 0 back at round 25)")
for a in ARMS:
    rec, caps = [], []
    for s in seeds:
        r, b = get("X~RJ", a, s, "plain"), get("X", a, s, "plain")
        te, tb = tr(r), tr(b)
        if te is None or tb is None or len(te) != 40 or len(tb) != 40:
            continue
        bad = [t for t in range(25, 40) if te[t] - tb[t] > 0.02]
        rec.append(0 if not bad else bad[-1] + 1 - 25)
        if "sg" in r:
            caps.append(sum(1 for e in r["sg"] if 25 <= e[0] <= 27 and e[4] < 1.0))
    print(f"  {SHORT[a]:13s} recovery rounds after return (<= 0.02): {rec}" + (f"  TR caps r25-27: {caps}" if caps else ""))

# ---- trust-region binding per scenario (SAFE2 / ~pm)
print("\n=== trust-region caps in rounds 15-39 (per seed)")
for w in SCEN:
    for a in (SAFE2, PM):
        c = [sum(1 for e in get(w, a, s, "plain")["sg"] if e[0] >= 15 and e[4] < 1.0) if get(w, a, s, "plain") and
             "sg" in get(w, a, s, "plain") else None for s in seeds]
        c += [f"caps all rounds {sum(1 for e in get(w, a, s, 'plain')['sg'] if e[4] < 1.0)}" for s in seeds
              if get(w, a, s, "plain") and "sg" in get(w, a, s, "plain") and get(w, a, s, "plain")["T"] != 40]
        print(f"  {w:6s} {SHORT[a]:9s} {c}")

# ---- reading rules
print("\n=== reading rules (prereg_dr1.md)")
for w in SCEN:
    for a in ARMS:
        st = summary[(w, a, "plain")]["d1"] == 0 and summary[(w, a, "PP2")]["d1"] == 0
        hurt = w != "X" and np.mean([x for x in summary[(w, a, "PP2")]["dF"] if np.isfinite(x)] or [np.inf]) > 0.05
        print(f"  R1/R2 {w:6s} {SHORT[a]:13s} stable={st} materially_hurt={hurt}")
for w in SCEN:
    g = summary[(w, SAFE2, FN, "PP2")]
    m = np.mean([x for x in g["gap"] if np.isfinite(x)] or [np.inf])
    worse = sum(x > 0 for x in g["gap"] if np.isfinite(x))
    print(f"  R3 {w:6s} SAFE2 worse than FedNova-clip: {m > 0.02 and worse >= 3} (mean {m:+.4f}, worse {worse}/4)")
for w in SCEN:
    print(f"  R4 {w:6s} SAFE2 beats FedAvg-n on >= 3/4: {summary[(w, SAFE2, FA, 'PP2')]['wins'] >= 3}")
pm_stable = all(summary[(w, PM, dep)]["d1"] == 0 for w in SCEN for dep in ("plain", "PP2"))
xg = float(np.mean(summary[("X", PM, SAFE2, "PP2")]["gap"]))
ch, dm = summary[("X~CH", PM, SAFE2, "PP2")]["wins"], summary[("X~DM", PM, SAFE2, "PP2")]["wins"]
print(f"  R5 pm: stable {pm_stable}; X cost vs SAFE2 {xg:+.4f} (<= +0.01: {xg <= 0.01}); wins CH {ch}/4, DM {dm}/4 "
      f"-> worth confirming: {pm_stable and xg <= 0.01 and ch >= 3 and dm >= 3}")
