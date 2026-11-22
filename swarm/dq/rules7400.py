"""Apply swarm/dq/prereg_7400.md mechanically.  usage: python rules7400.py out/conf7400.txt"""
import re
import sys
rows = {}
for line in open(sys.argv[1]):
    if " | " not in line:
        continue
    tag, arm, mode, rest = [x.strip() for x in line.split(" | ")]
    m = re.match(r"([-\d.e+]+) ± ([-\d.e+]+) @ \(([^)]*)\)( EDGE)?", rest)
    rows[(re.sub(r" (D=|S=|seed=)\S+", "", tag), arm, mode)] = (float(m.group(1)), bool(m.group(4)), m.group(3))
W = [w for w in dict.fromkeys(k[0] for k in rows) if "m=inf" not in w]
C = ("EBDFC-K0.4-DQZ", "PP2")
v = lambda w, a, md: rows[(w, a, md)][0]
edge = lambda w, *keys: any(rows[(w,) + k][1] for k in keys)
print(f"{len(W)} rule worlds: {W}\n")
m1 = [(w, v(w, *C) / v(w, "EBDFC-K0.4", "PP2"), edge(w, C, ("EBDFC-K0.4", "PP2"))) for w in W]
print("M1 COVER+DC+DQ (DQZ, PP2) <= 1.00 x COVER+DC (EBDFC-K0.4, PP2) in every world:")
for w, r, e in m1:
    print(f"   {w:32s} {r:.3f}{'  [edge]' if e else ''}")
M1 = all(r <= 1.0 for _, r, _ in m1)
print(f"M1 -> {'PASS' if M1 else 'FAIL'}" + (" (provisional: a deciding cell is edge-flagged)"
      if any(e and r > 0.98 for _, r, e in m1) else "") + "\n")
ss = [w for w in W if w.startswith("S1") and "m=sn" in w and "lr0=0.02" in w][0]
r2 = v(ss, *C) / v(ss, "COVER", "PP2")
print(f"M2 S1 small step: DQZ (PP2) / COVER+PP2 = {r2:.3f}{'  [edge]' if edge(ss, C, ('COVER', 'PP2')) else ''} (need < 1.00)"
      f" -> {'PASS' if r2 < 1 else 'FAIL'}\n")
m3 = [(w, v(w, "COVER-DQ", "PP2") / v(w, "COVER", "PP2"), edge(w, ("COVER-DQ", "PP2"), ("COVER", "PP2"))) for w in W]
print("M3 COVER+DQ (COVER-DQ, PP2) <= 1.01 x COVER+PP2 in every world:")
for w, r, e in m3:
    print(f"   {w:32s} {r:.3f}{'  [edge]' if e else ''}")
M3 = all(r <= 1.01 for _, r, _ in m3)
print(f"M3 -> {'PASS' if M3 else 'FAIL'}\n")
sn_w = [w for w in W if (w.startswith("S1") and "lr0=0.2" in w) or (w.startswith("H") and "m=tiny" in w)]
m4 = [(w, v(w, *C) / v(w, "EBDFC-K0.4", "PP2")) for w in sn_w]
print("M4 sample-noise-dominated worlds (S1 sn, S1 tiny, H tiny): DQZ (PP2) <= 0.85 x COVER+DC (PP2):")
for w, r in m4:
    print(f"   {w:32s} {r:.3f}")
M4 = all(r <= 0.85 for _, r in m4)
print(f"M4 -> {'PASS' if M4 else 'FAIL'}\n")
inf = [k for k in rows if "m=inf" in k[0]]
if inf:
    w0 = inf[0][0]
    prs = [(a, b, md) for a, b in (("COVER-DQ", "COVER"), ("EBDFC-K0.4-DQZ", "EBDFC-K0.4")) for md in ("plain", "PP2")
           if (w0, a, md) in rows and (w0, b, md) in rows]
    ok = bool(prs) and all(abs(v(w0, a, md) / v(w0, b, md) - 1) < 1e-9 for a, b, md in prs)
    print(f"S0 sanity (m = inf: DQ arms == non-DQ arms): {'ok' if ok else 'BROKEN -> run invalid'}\n")
print("Reported (no rule), ratio to COVER+PP2 (PP2 deployment):")
arms = ["COVER", "COVER-DQ", "EBDFC-K0.4", "EBDFC-K0.4-DQ", "EBDFC-K0.4-DQZ", "EBDFC-K0.4-DQG", "ODFC-EMP", "ODFC-DQ"]
print(f"   {'world':32s} " + " ".join(f"{a[-9:]:>9s}" for a in arms))
for w in W:
    print(f"   {w:32s} " + " ".join(f"{v(w, a, 'PP2') / v(w, 'COVER', 'PP2'):9.3f}" for a in arms))
print(f"\nSUMMARY: M1 {'PASS' if M1 else 'FAIL'}, M2 {'PASS' if r2 < 1 else 'FAIL'}, M3 {'PASS' if M3 else 'FAIL'}, "
      f"M4 {'PASS' if M4 else 'FAIL'}")
