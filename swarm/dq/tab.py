"""Table of M0-DQ results: python tab.py out/dev7210.txt -> per world line, each arm: plain and PP2 excess,
ratios to COVER plain and to COVER+PP2 (same world)."""
import sys, re
rows = {}
for line in open(sys.argv[1]):
    if "|" not in line:
        continue
    tag, arm, mode, rest = [x.strip() for x in line.split("|")]
    val = float(rest.split("±")[0]); edge = "EDGE" in rest
    rows.setdefault(tag, {})[(arm, mode)] = (val, edge)
arms = ["COVER", "COVER-DQ", "EBDFC-K0.4", "EBDFC-K0.4-DQ", "EBDFC-K0.4-DQZ", "EBDFC-K0.4-DQG", "ODFC-EMP", "ODFC-DQ"]
for tag in rows:
    R = rows[tag]
    cp, cq = R.get(("COVER", "plain"), (None,))[0], R.get(("COVER", "PP2"), (None,))[0]
    print(f"\n{tag}")
    print(f"  {'arm':16s} {'plain':>9s} {'/COVER':>7s} {'PP2':>9s} {'/COVER':>7s} {'/COV+PP2':>8s}")
    for a in arms:
        if (a, "plain") not in R:
            continue
        p, e1 = R[(a, "plain")]; q, e2 = R[(a, "PP2")]
        print(f"  {a:16s} {p:9.5f} {p / cp:7.3f} {q:9.5f} {q / cp:7.3f} {q / cq:8.3f}"
              + ("  [edge]" if e1 or e2 else ""))
