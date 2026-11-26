"""analyze_strategic_sn.py - tables and the preregistered rules (code/results/strategic/prereg_strategic_sn.md) for an
eval file of strategic_smallnet.py.   usage: python analyze_strategic_sn.py EVAL.jsonl"""
import sys
import json
import numpy as np

DC, DQ, DQD = "EBDFC-k0.4", "EBDFC-k0.4-dq-tz", "EBDFC-k0.4-dq-tz-cap2-shat"
INF = 99.0


def main(path):
    R = [json.loads(x) for x in open(path)]
    get = {(r["world"], r["arm"], r["seed"], r["attack"], r["att"]): r for r in R}
    seeds = sorted({r["seed"] for r in R})
    worlds = [w for w in ("S2", "Q") if any(r["world"] == w for r in R)]
    n = len(seeds)
    need = int(np.ceil(0.75 * n))
    out = [f"file {path}; seeds {seeds[0]}-{seeds[-1]} (n={n}); xent = uniform test xent (last 4 evals); "
           f"hon = mean over the honest clients; W = attacker's mean realised aggregation share; diverged = {INF}"]

    def v(w, a, s, att, ai, key):
        r = get.get((w, a, s, att, ai))
        if r is None or r.get("xent") is None:
            return INF
        if key == "hon" and att == "none":            # honest run: honest-only xent w.r.t. the same attacker index
            return float(np.mean([x for k, x in enumerate(r["pc"]) if k != ai]))
        return r[key]
    ok = {}
    for w in worlds:
        out.append(f"\n== world {w}")
        for a in (DC, DQ, DQD):
            x0 = np.array([v(w, a, s, "none", None, "xent") for s in seeds])
            out.append(f"{a:28s} honest xent {x0.mean():.4f}")
        for att in ("nslie", "nlie"):
            for ai in (0, 3):
                out.append(f"  attack {att} by client {ai}:  arm, hon-xent attacked, d vs same arm honest (wins = worse), "
                           f"W_a, max w/p, own-xent d")
                for a in (DC, DQ, DQD):
                    h1 = np.array([v(w, a, s, att, ai, "hon") for s in seeds])
                    h0 = np.array([float(np.mean([x for k, x in enumerate(get[(w, a, s, "none", None)]["pc"]) if k != ai]))
                                   if get.get((w, a, s, "none", None)) and get[(w, a, s, "none", None)].get("xent")
                                   else INF for s in seeds])
                    d = h1 - h0
                    W = np.array([get[(w, a, s, att, ai)]["W"] or 0 for s in seeds if get.get((w, a, s, att, ai))
                                  and get[(w, a, s, att, ai)].get("W") is not None])
                    wr = np.array([get[(w, a, s, att, ai)]["wratio"] or 0 for s in seeds
                                   if get.get((w, a, s, att, ai)) and get[(w, a, s, att, ai)].get("wratio") is not None])
                    o1 = np.array([v(w, a, s, att, ai, "own") for s in seeds])
                    o0 = np.array([get[(w, a, s, "none", None)]["pc"][ai] if get.get((w, a, s, "none", None)) and
                                   get[(w, a, s, "none", None)].get("xent") else INF for s in seeds])
                    out.append(f"    {a:28s} {h1.mean():.4f}  d {d.mean():+.4f} ({(d > 0).sum()}/{n})  W {W.mean():.3f}  "
                               f"max {wr.max() if len(wr) else 0:.2f}  own {np.mean(o1 - o0):+.4f}")
                    ok[(w, att, ai, a)] = dict(d=d, W=W, wr=wr)
    # ---- preregistered rules (see the prereg); evaluated on nslie (the capture attack of 12 Thm S2)
    out.append(f"\n== preregistered rules (n = {n}; 'wins' threshold {need}/{n})")
    fam = {"R1": [], "R2": [], "R2b": [], "R3": []}
    for w in worlds:
        for ai in (0, 3):
            c = ok[(w, "nslie", ai, DQ)]
            r1 = bool(c["d"].mean() > 0 and (c["d"] > 0).sum() >= need and c["W"].mean() >= 0.50)
            fam["R1"].append(r1)
            out.append(f"R1  capture    {w} a={ai}: DQ under nslie: hon d {c['d'].mean():+.4f} ({(c['d'] > 0).sum()}/{n} worse), "
                       f"W {c['W'].mean():.3f} (need d > 0, >= {need}/{n}, W >= .50) -> {'PASS' if r1 else 'FAIL'}")
            e = ok[(w, "nslie", ai, DQD)]
            r2 = bool(e["d"].mean() <= 0.010)
            fam["R2"].append(r2)
            out.append(f"R2  neutralise {w} a={ai}: defended under nslie: hon d {e['d'].mean():+.4f} (<= +0.010) -> "
                       f"{'PASS' if r2 else 'FAIL'}")
            r2b = bool(e["d"].mean() <= 0.2 * c["d"].mean() and e["wr"].max() <= 2.0 + 1e-9)
            fam["R2b"].append(r2b)
            out.append(f"R2b bounded    {w} a={ai}: defended hon d {e['d'].mean():+.4f} <= 0.2 x DQ's {0.2 * c['d'].mean():+.4f}, "
                       f"max w/p {e['wr'].max():.3f} <= 2 -> {'PASS' if r2b else 'FAIL'}")
        x_dq = np.array([v(w, DQ, s, "none", None, "xent") for s in seeds])
        x_dqd = np.array([v(w, DQD, s, "none", None, "xent") for s in seeds])
        x_dc = np.array([v(w, DC, s, "none", None, "xent") for s in seeds])
        r3 = bool((x_dqd - x_dq).mean() <= 0.005)
        fam["R3"].append(r3)
        out.append(f"R3  no cost    {w}: honest defended - DQ {np.mean(x_dqd - x_dq):+.4f} (<= +0.005) -> {'PASS' if r3 else 'FAIL'}"
                   f"   [secondary: defended - DC {np.mean(x_dqd - x_dc):+.4f}, DQ - DC {np.mean(x_dq - x_dc):+.4f}]")
    for f_, v_ in fam.items():
        out.append(f"family {f_}: {'PASS' if all(v_) else 'FAIL'} ({sum(v_)}/{len(v_)})")
    verdict = {"capture real (R1)": all(fam["R1"]), "defence bounds it at no honest cost (R2b + R3)":
               all(fam["R2b"]) and all(fam["R3"]), "defence neutralises (R2, the 12 claim)": all(fam["R2"])}
    for k_, v_ in verdict.items():
        out.append(f"CLAIM {k_}: {'PASS' if v_ else 'FAIL'}")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
