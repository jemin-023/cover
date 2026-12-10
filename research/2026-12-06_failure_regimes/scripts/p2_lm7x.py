"""W19: the LM7 Q/L extension (code/results/lm/lm7x_wL0.jsonl, seeds 140-149, laptop bf16) was never analysed.
Pairs per seed, same device. Also pools with the original LM7 Q/L seeds 130-139 (lm7_wL0.jsonl, same laptop) as
a descriptive secondary. Exploratory: LM7's prereg covered 130-149 only for X/H/S1; Q/L were secondary, no pass rule.
D1 = any eval mark above the run's own untrained mean CE. Usage: py -3 -I p2_lm7x.py <repo root>"""
import json, os, sys
import numpy as np
root = sys.argv[1] if len(sys.argv) > 1 else "."
def load(fn):
    p = os.path.join(root, "code/results/lm", fn)
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()] if os.path.exists(p) else []
def key(rows):
    return {(r["world"], r["arm"], r["seed"]): r for r in rows}
def d1(r):
    b = np.mean(r["base_pc"])
    return any(np.mean(c) > b for _, c in r["hist"]) or not np.isfinite(r["xent"])
def pair(Kd, w, a, b, seeds):
    d = np.array([Kd[(w, a, s)]["xent"] - Kd[(w, b, s)]["xent"] for s in seeds if (w, a, s) in Kd and (w, b, s) in Kd])
    if not len(d):
        return "n=0"
    w_ = np.sort([(d[i] + d[j]) / 2 for i in range(len(d)) for j in range(i, len(d))])
    return f"n={len(d):2d} mean {d.mean():+.4f} median {np.median(d):+.4f} HL {np.median(w_):+.4f} wins {(d < 0).sum()}/{len(d)}"
X = key(load("lm7x_wL0.jsonl"))
O = key([r for r in load("lm7_wL0.jsonl") if r["world"] in ("Q", "L")])
print(f"lm7x rows {len(X)}; original LM7 Q/L rows {len(O)} seeds {sorted({k[2] for k in O})}")
for w in ("Q", "L"):
    print(f"== world {w}")
    for name, Kd, seeds in (("ext 140-149", X, range(140, 150)), ("orig 130-139", O, range(130, 140)),
                            ("pooled 130-149", {**O, **X}, range(130, 150))):
        print(f"  [{name}]")
        for a, b in (("COVER-clip", "FedNova-clip"), ("COVER-clip+PP2", "FedNova-clip+PP2"), ("COVER-clip+PP2", "COVER-clip")):
            print(f"    {a} - {b}: {pair(Kd, w, a, b, seeds)}")
        for a in ("COVER-clip", "FedNova-clip"):
            bl = [s for s in seeds if (w, a, s) in Kd and d1(Kd[(w, a, s)])]
            print(f"    D1 {a}: {len(bl)} {bl}")
