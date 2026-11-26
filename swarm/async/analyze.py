"""analyze.py — tables for swarm/async/REPORT.md from out/main.jsonl and out/deadline.jsonl.
Metric = mean over wall-clock t in {25,30,35,40} of E[F_pi - F*] (fresh eval worlds/noise at the tuned point).
t_hit = first wall-clock time at which the arm's mean curve reaches sync COVER's value at t = 40 (interpolated)."""
import json
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TG = np.arange(1, 41)


def load(name):
    p = os.path.join(HERE, "out", name)
    return [json.loads(x) for x in open(p)] if os.path.exists(p) else []


def t_hit(curve, target):
    c = np.asarray(curve)
    idx = np.nonzero(c <= target)[0]
    if len(idx) == 0:
        return float("nan")
    i = idx[0]
    if i == 0:
        return float(TG[0])
    t0, t1, c0, c1 = TG[i - 1], TG[i], c[i - 1], c[i]
    return float(t0 + (c0 - target) / (c0 - c1) * (t1 - t0))


def table(rows, ref_arms=("S-COVER", "S-DC")):
    out = []
    for wn in dict.fromkeys(r["world"] for r in rows):
        R = {r["arm"]: r for r in rows if r["world"] == wn}
        ref = R.get("S-COVER") or R.get("S-COVER-D1.0")
        target = ref["curve"][-1]
        out.append(f"\n## world {wn}  (target for t_hit = sync COVER at t=40: {target:.5f})")
        out.append(f"{'arm':22s} {'metric':>9s} {'se':>8s} {'/S-COVER':>9s} {'/S-DC':>7s} {'t_hit':>6s}  tuned(es,beta)")
        for an, r in R.items():
            rc = r["metric"] / ref["metric"]
            rd = r["metric"] / R["S-DC"]["metric"] if "S-DC" in R else float("nan")
            out.append(f"{an:22s} {r['metric']:9.5f} {r['se']:8.5f} {rc:9.3f} {rd:7.3f} {t_hit(r['curve'], target):6.1f}"
                       f"  ({r['eta_s']}, {r['beta']}){' EDGE' if r['edge'] else ''}"
                       + (f"  shares={np.round(r['report_frac'], 3).tolist()}" if r.get("report_frac") else ""))
    return "\n".join(out)


if __name__ == "__main__":
    txt = "# main (sync vs async)\n" + table(load("main.jsonl")) + "\n\n# deadline sweep (sync)\n" + table(load("deadline.jsonl"))
    open(os.path.join(HERE, "out", "summary.txt"), "w").write(txt)
    print(txt)
