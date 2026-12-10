"""Apply the rules of prereg_sc_smallnet.md to the confirmatory rows. usage: python rules_sc.py conf_sc.jsonl"""
import sys
import json
from math import comb
import numpy as np

rows = [json.loads(x) for x in open(sys.argv[1])]
SEEDS = range(3100, 3140)
idx = {(r["world"], r["lrx"], r["arm"], r["seed"]): r for r in rows}
cells = [(w, x) for w in ("S2", "REV") for x in (1.0, 2.0, 3.0)]


def F(r, d):
    return np.inf if r[f"F_{d}"] is None else r[f"F_{d}"]


def sign_p(wins, n):
    return sum(comb(n, k) for k in range(wins, n + 1)) / 2 ** n


ok = {}
missing = [(w, x, a, s) for w, x in cells for a in ("SAFE2", "SAFE2SC") for s in SEEDS if (w, x, a, s) not in idx]
print(f"rows {len(rows)}, missing {len(missing)}")
b_sc = sum(idx[(w, x, "SAFE2SC", s)]["blow_plain"] for w, x in cells if x >= 2 for s in SEEDS)
b_s2 = sum(idx[(w, x, "SAFE2", s)]["blow_plain"] for w, x in cells if x >= 2 for s in SEEDS)
print(f"H1: plain blow-ups at lrx 2-3: SC {b_sc}, SAFE2 {b_s2}")
ok["H1"] = "not testable" if b_s2 == 0 else bool(b_sc <= 1 and b_sc < b_s2)
h2 = h3 = h4 = True
for w, x in cells:
    a = [idx[(w, x, "SAFE2SC", s)] for s in SEEDS]; b = [idx[(w, x, "SAFE2", s)] for s in SEEDS]
    dp = np.array([F(i, "plain") - F(j, "plain") for i, j in zip(a, b)])
    dq = np.array([F(i, "PP2") - F(j, "PP2") for i, j in zip(a, b)])
    wins = int((dp < 0).sum())
    oa = np.median([i["osc"] if i["osc"] is not None else np.inf for i in a])
    ob = np.median([j["osc"] if j["osc"] is not None else np.inf for j in b])
    dqm = float(np.mean(dq)) if np.all(np.isfinite(dq)) else np.inf
    c2 = np.median(dp) < 0 and wins >= 28
    c3 = dqm <= 0.03
    c4 = oa <= 0.5 * ob
    h2 &= c2; h3 &= c3; h4 &= c4
    print(f"{w:4s} lrx {x:.0f}: plain dF median {np.median(dp):+.4f} mean {np.mean(dp):+.4f} wins {wins}/40 "
          f"(sign p {sign_p(wins, 40):.1e}) H2 {c2} | PP2 dF mean {dqm:+.4f} median {np.median(dq):+.4f} "
          f"wins {(dq < 0).sum()}/40 H3 {c3} | osc {oa:.4f} vs {ob:.4f} H4 {c4} | "
          f"blow plain SC {sum(i['blow_plain'] for i in a)} SAFE2 {sum(j['blow_plain'] for j in b)}, "
          f"PP2 SC {sum(i['blow_PP2'] for i in a)} SAFE2 {sum(j['blow_PP2'] for j in b)} | "
          f"fires {np.mean([i['fires'] for i in a]):.1f}")
ok.update(H2=bool(h2), H3=bool(h3), H4=bool(h4))
print("RULES:", ok)
print("VERDICT:", "PASS" if all(v is True for v in ok.values()) else "NOT ALL PASS")
