"""show_diag_lm8.py - print a diag_lm8.py trace: per round, lr, mean test loss, |server update|, |theta|, per-client
train loss (first step -> last steps) and, averaged over the lower layers 0-9 and over the top layers 10-11, each
client's report norm and clip factor.  usage: python code/lm/show_diag_lm8.py diag_X148.json [rounds]"""
import sys
import json
import numpy as np

d = json.load(open(sys.argv[1]))
R = int(sys.argv[2]) if len(sys.argv) > 2 else 40
ev = {t: float(np.mean(c)) for t, c in d["hist"]}
print(d["arm"], d["world"], d["seed"], d["hp"], d["amp"], "std metric", d["xent_std"], "PP2", d["pp2"])
for r in d["rounds"][:R]:
    t = r["t"]
    cl = {c["k"]: c for c in r["clients"]}
    lo = [x for x in r["layers"] if x["l"] < 10]
    hi = [x for x in r["layers"] if x["l"] >= 10]

    def per(layers, key):
        out = {}
        for x in layers:
            for k, v in zip(x["ks"], x[key]):
                out.setdefault(k, []).append(v)
        return {k: float(np.mean(v)) for k, v in out.items()}
    yl, cfl, yh = per(lo, "ynorm"), per(lo, "clipf"), per(hi, "ynorm")
    ulo = float(np.sqrt(sum(x["upd"] ** 2 for x in lo)))
    uhi = float(np.sqrt(sum(x["upd"] ** 2 for x in hi)))
    s = f"t{t:2d} lr {r['lr']:.3f} ev {ev.get(t, float('nan')):.3f} upd lo {ulo:.3f} hi {uhi:.3f} |th| {r['theta_tot']:.2f} |"
    for k in sorted(cl):
        c = cl[k]
        s += (f" k{k}:{c['steps']}s {c['loss_first']:.2f}>{c['loss_last']:.2f}"
              f" y{yl.get(k, float('nan')):.2f}/{yh.get(k, float('nan')):.2f} c{cfl.get(k, float('nan')):.2f}")
    if r.get("sg"):
        s += f" | sg {r['sg']}"
    print(s)
