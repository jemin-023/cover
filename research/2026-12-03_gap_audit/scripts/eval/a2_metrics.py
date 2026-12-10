"""COVER-clip vs FedNova-clip, paired by (world, seed), under alternative metrics available in the rows."""
from common import *
CAMPS = [("LM3", "lm3_w*.jsonl", ["X"]), ("LM5", "lm5_w*.jsonl", ["X"]), ("LM4", "lm4_w*.jsonl", ["H", "S1"]),
         ("LM6 T=120", "lm6_w*.jsonl", ["X", "H"]), ("LM7", "lm7_w*.jsonl", ["X", "H", "S1", "Q", "L"]),
         ("LM7x (unreported laptop seeds 140-149)", "lm7x_w*.jsonl", ["Q", "L"]), ("LM8", "lm8_w*.jsonl", ["X", "H"]),
         ("LM2e", "lm2e_w*.jsonl", ["X", "H", "S1"])]
A, B = "COVER-clip", "FedNova-clip"
for name, pat, worlds in CAMPS:
    I = index(load(pat))
    for w in worlds:
        seeds = sorted(s for (ww, a, s) in I if ww == w and a == A and (w, B, s) in I)
        if name.startswith("LM7") and not name.startswith("LM7x") and w in ("Q", "L"):
            seeds = [s for s in seeds if 130 <= s <= 139]
        print(f"=== {name} world {w}  seeds {seeds[0]}-{seeds[-1]} n={len(seeds)}")
        ra = [I[(w, A, s)] for s in seeds]; rb = [I[(w, B, s)] for s in seeds]
        bl = [s for s, r in zip(seeds, ra) if strict_blow(r)]
        blb = [s for s, r in zip(seeds, rb) if strict_blow(r)]
        print(f"   D1 (strict) blow-ups COVER-clip {len(bl)} {bl}; FedNova-clip {len(blb)} {blb}")
        for key, lab in [("xent", "F_pi uniform (headline)"), ("mixt", "n-weighted CE (FedAvg objective)"),
                         ("worst", "worst-client CE"), ("weak", "weak clients 3,4")]:
            d = [F(x, key) - F(y, key) for x, y in zip(ra, rb)]
            print(f"   {lab:34s} {desc(d)}")
        for k in range(5):
            d = [x["pc"][k] - y["pc"][k] if x.get("pc") and y.get("pc") else np.nan for x, y in zip(ra, rb)]
            d = [v for v in d if np.isfinite(v)]
            print(f"   client {k} CE                        {desc(d)}")
        d = [-(x["acc"] - y["acc"]) for x, y in zip(ra, rb) if "acc" in x and "acc" in y]
        print(f"   -(mean token acc)                  {desc(d)}")
        if bl:
            keep = [i for i, s in enumerate(seeds) if s not in bl]
            d = [F(ra[i]) - F(rb[i]) for i in keep]
            print(f"   F_pi excluding COVER D1 seeds      {desc(d)}")
