"""Apply swarm/robust/prereg_7300.md to out/conf7300.out."""
import re
rows = {}
for line in open("out/conf7300.out"):
    if " | " not in line:
        continue
    tag, arm, mode, rest = [x.strip() for x in line.split(" | ")]
    m = re.match(r"([-\d.e+]+) ± ([-\d.e+]+) @ \(([^)]*)\)( EDGE)?", rest)
    rows[(re.sub(r" (D=|seed=)\S+", "", tag), arm, mode)] = (float(m.group(1)), bool(m.group(4)), m.group(3))
W = sorted({k[0] for k in rows})
c1 = lambda w: rows[(w, "BAWB10", "PP2")]
r = lambda w, a, m: c1(w)[0] / rows[(w, a, m)][0]
flag = lambda w, *keys: any(rows[(w,) + k][1] for k in keys)
cov = [w for w in W if r(w, "COVER", "plain") <= 1.0]
pp2 = [r(w, "COVER", "PP2") for w in W]
xh = [w for w in W if w.split()[0] in ("X", "H")]
het = [w for w in xh if re.search(r"hhet=0\.[37]|hspread=(0\.5|1\.0)", w)]
print(f"R1 C1 <= COVER in {len(cov)}/24 ->", "PASS" if len(cov) == 24 else "FAIL",
      [(w, round(r(w, 'COVER', 'plain'), 3), 'flag' if flag(w, ('BAWB10', 'PP2'), ('COVER', 'plain')) else '') for w in W if w not in cov])
print(f"R2 C1 <= COVER+PP2 in {sum(x <= 1 for x in pp2)}/24 (need 20), max ratio {max(pp2):.3f} (need <= 1.05) ->",
      "PASS" if sum(x <= 1 for x in pp2) >= 20 and max(pp2) <= 1.05 else "FAIL")
print(f"R3 C1 < TOP in {sum(r(w, 'TOP', 'plain') < 1 for w in xh)}/{len(xh)} X/H worlds ->",
      "PASS" if all(r(w, 'TOP', 'plain') < 1 for w in xh) else "FAIL")
print(f"R4 C1 <= 0.80 COVER in {sum(r(w, 'COVER', 'plain') <= .8 for w in het)}/{len(het)} heterogeneous-curvature X/H worlds, max",
      f"{max(r(w, 'COVER', 'plain') for w in het):.3f} ->", "PASS" if all(r(w, 'COVER', 'plain') <= .8 for w in het) else "FAIL")
print("edge-flagged C1 cells:", [w for w in W if rows[(w, 'BAWB10', 'PP2')][1]])
print("S1 lr0=.02 row:", {k[1] + '/' + k[2]: v for k, v in rows.items() if k[0].startswith('S1') and 'lr0=0.02' in k[0]})
