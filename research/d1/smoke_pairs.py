"""Paired summary of a TRC smoke file: SAFE2 vs SAFE2~trc per seed, plain + PP2, plus per-run oscillation of eval marks."""
import json, sys, numpy as np
rows = [json.loads(l) for l in open(sys.argv[1])]
A, B = "COVER-rtr2-r0-clip", "COVER-rtr2-r0-clip~trc"
def g(arm, s): 
    r = [x for x in rows if x["arm"] == arm and x["seed"] == s]; return r[-1] if r else None
seeds = sorted({x["seed"] for x in rows})
for dep in ("", "+PP2"):
    d = []
    for s in seeds:
        a, b = g(A + dep, s), g(B.replace("~trc", "") + dep if False else (A + "~trc" + dep), s)
        if a and b:
            osc = lambda x: np.std([np.dot(h[1], [.2]*5) for h in x["hist"][-4:]]) if x["hist"] else float("nan")
            d.append(b["xent"] - a["xent"])
            print(f"seed {s} {dep or 'plain'}: SAFE2 {a['xent']:.4f} +TRC {b['xent']:.4f} d {b['xent']-a['xent']:+.4f}  "
                  f"worst {a['worst']:.3f}->{b['worst']:.3f}  osc(last4 marks) {osc(a):.4f}->{osc(b):.4f}"
                  + (f"  trc binds {sum(t[2] for t in b.get('trc', []))}" if dep == "" else ""))
    if d: print(f"  {dep or 'plain'}: n={len(d)} mean d {np.mean(d):+.4f} median {np.median(d):+.4f} wins {sum(x<0 for x in d)}/{len(d)} range [{min(d):+.4f},{max(d):+.4f}]")
