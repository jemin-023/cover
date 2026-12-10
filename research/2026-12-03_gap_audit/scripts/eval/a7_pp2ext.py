from common import *
I = index(load("lm7x_w*.jsonl")); J = index(load("lm7_w*.jsonl"))
for w in ("Q", "L"):
    for lab, II, rng in (("reported 130-139", J, range(130,140)), ("unreported 140-149", I, range(140,150))):
        ss = [s for s in rng if (w, "COVER-clip+PP2", s) in II]
        bl = [s for s in ss if strict_blow(II[(w, "COVER-clip", s)])]
        d = np.array([F(II[(w, "COVER-clip+PP2", s)]) - F(II[(w, "COVER-clip", s)]) for s in ss])
        dn = np.array([F(II[(w, "COVER-clip+PP2", s)]) - F(II[(w, "COVER-clip", s)]) for s in ss if s not in bl])
        print(f"{w} {lab}: all {desc(d)}\n     excl COVER D1 {bl}: {desc(dn)}")
    dd = []
    for II, rng in ((J, range(130,140)), (I, range(140,150))):
        dd += [F(II[(w, "COVER-clip+PP2", s)]) - F(II[(w, "COVER-clip", s)]) for s in rng]
    print(f"{w} pooled 20: {desc(dd)}")
import os, datetime
for f in ["lm7_wL0.jsonl", "lm7x_wL0.jsonl", "lm7_analysis.txt"]:
    print(f, datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(RES, f))))
