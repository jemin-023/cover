"""Apply the rules of prereg_pw_smallnet.md to the confirmatory rows. usage: python rules_pw.py conf_pw.jsonl"""
import sys
import json
import numpy as np

idx = {}
for x in open(sys.argv[1]):
    r = json.loads(x)
    idx.setdefault((r["world"], r["scen"], r["arm"], r["seed"]), r)
SEEDS = range(4100, 4140)
WORLDS = ("S2", "REV")
SCENS = ("X", "CH", "DM", "S8", "D0", "RJ")
missing = [(w, c, a, s) for w in WORLDS for c in SCENS for a in ("SAFE2", "PW") for s in SEEDS
           if (w, c, a, s) not in idx]
print(f"rows {len(idx)}, missing {len(missing)}")


def F(r, d):
    return np.inf if r[f"F_{d}"] is None else r[f"F_{d}"]


def cell(w, c):
    a = [idx[(w, c, "PW", s)] for s in SEEDS]
    b = [idx[(w, c, "SAFE2", s)] for s in SEEDS]
    dq = np.array([F(i, "PP2") - F(j, "PP2") for i, j in zip(a, b)])
    dp = np.array([F(i, "plain") - F(j, "plain") for i, j in zip(a, b)])
    with np.errstate(invalid="ignore"):
        dqm = float(np.mean(dq)) if np.all(np.isfinite(dq)) else np.inf
    return dict(dq=dqm, dqmed=float(np.median(dq)), dqw=int((dq < 0).sum()), dpmed=float(np.median(dp)),
                dpw=int((dp < 0).sum()),
                bp_pw=int(sum(i["blow_plain"] for i in a)), bp_s2=int(sum(j["blow_plain"] for j in b)),
                bq_pw=int(sum(i["blow_PP2"] for i in a)), bq_s2=int(sum(j["blow_PP2"] for j in b)))


C = {(w, c): cell(w, c) for w in WORLDS for c in SCENS}
for (w, c), v in C.items():
    print(f"{w:4s} {c:3s}: PP2 dF mean {v['dq']:+.4f} med {v['dqmed']:+.4f} wins {v['dqw']}/40 | plain dF med "
          f"{v['dpmed']:+.4f} wins {v['dpw']}/40 | blow plain PW {v['bp_pw']} SAFE2 {v['bp_s2']} | "
          f"PP2 PW {v['bq_pw']} SAFE2 {v['bq_s2']}")
ok = {}
b_pw = sum(C[(w, "CH")]["bp_pw"] for w in WORLDS)
b_s2 = sum(C[(w, "CH")]["bp_s2"] for w in WORLDS)
print(f"H1: CH plain blow-ups PW {b_pw}, SAFE2 {b_s2}")
ok["H1"] = "not testable" if b_s2 < 4 else bool(b_pw <= 0.5 * b_s2 and b_pw < b_s2)
ok["H2"] = bool(all(C[(w, "X")]["dq"] <= 0.010 for w in WORLDS))
ok["H3"] = bool(all(C[(w, c)]["dq"] <= 0.015 and C[(w, c)]["bp_pw"] <= C[(w, c)]["bp_s2"] + 1
                    for w in WORLDS for c in ("DM", "S8", "D0", "RJ")))
q_pw = sum(C[(w, "CH")]["bq_pw"] for w in WORLDS)
q_s2 = sum(C[(w, "CH")]["bq_s2"] for w in WORLDS)
ok["H4"] = bool(q_pw <= q_s2 and all(C[(w, "CH")]["dq"] <= 0.010 for w in WORLDS))
print(f"H4: CH PP2 blow-ups PW {q_pw}, SAFE2 {q_s2}")
print("RULES:", ok)
print("VERDICT:", "PASS" if all(v is True for v in ok.values()) else "NOT ALL PASS")
