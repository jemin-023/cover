"""tab.py OUTFILE... : table of best metric per (world-config, arm, mode)."""
import sys, re, collections
rows = collections.OrderedDict()
for f in sys.argv[1:]:
    for L in open(f):
        if "|" not in L: continue
        tag, arm, mode, rest = [x.strip() for x in L.split("|")]
        v = float(rest.split()[0]); se = float(rest.split()[2]); at = rest.split("@")[1].strip()
        tag = re.sub(r" lr0=0.2 D=16| seed=7\d00| t2s=1.0", "", tag)
        rows.setdefault(tag, collections.OrderedDict()).setdefault(arm, {})[mode] = (v, se, at)
for tag, arms in rows.items():
    ref = arms.get("COVER", {}).get("plain", (None,))[0]
    print(f"\n## {tag}   (ratios to tuned COVER plain = {ref})")
    modes = ["plain", "PA3", "PA5", "PA8", "PA12", "PAhalf", "PP2", "PP4", "PP8"]
    print("arm".ljust(10) + "".join(m.rjust(15) for m in modes))
    for arm, md in arms.items():
        s = arm.ljust(10)
        for m in modes:
            if m in md:
                v = md[m][0]; s += (f"{v:.5f}" + (f"({v/ref:.2f})" if ref else "")).rjust(15)
            else:
                s += "-".rjust(15)
        print(s)
