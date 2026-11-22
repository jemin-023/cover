"""tab.py OUT [OUT...] -- table of the robustness runs: tuned excess per (world, arm, mode) and the ratios of
C1 = BAWB10+PP2 (the M0 recommended method) to the comparators. '*' marks an optimum on the grid edge."""
import re
import sys

rows = {}
for fn in sys.argv[1:]:
    for line in open(fn):
        if " | " not in line:
            continue
        tag, arm, mode, rest = [x.strip() for x in line.split(" | ")]
        m = re.match(r"([-\d.e+]+) ± ([-\d.e+]+) @ \(([^)]*)\)( EDGE)?", rest)
        if m:
            w = re.sub(r" (D=|seed=)\S+", "", tag)
            rows[(w, arm, mode)] = (float(m.group(1)), float(m.group(2)), bool(m.group(4)))

worlds = sorted({k[0] for k in rows}, key=lambda w: (w.split()[0] != "X", w.split()[0] != "H", w))
cols = [("COVER", "plain"), ("COVER", "PP2"), ("TOP", "plain"), ("EBDFC-P", "PP2"), ("BAWB10", "plain"),
        ("BAWB10", "PP2")]
print("world".ljust(56) + "".join(f"{a + '/' + m:>15s}" for a, m in cols) + "   C1/COV  C1/COV+PP2  C1/TOP")
for w in worlds:
    line = w.ljust(56)
    for c in cols:
        v = rows.get((w,) + c)
        line += f"{(f'{v[0]:.5f}' + ('*' if v[2] else ' ')) if v else '-':>15s}"
    c1 = rows.get((w, "BAWB10", "PP2"))
    for ref in (("COVER", "plain"), ("COVER", "PP2"), ("TOP", "plain")):
        r = rows.get((w,) + ref)
        line += f"  {c1[0] / r[0]:8.3f}" if c1 and r else "         -"
    print(line)
