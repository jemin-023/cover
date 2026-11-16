"""Delta(T=40) at the LM2-tuned server settings (X: COVER (1,.5) vs top-only (.3,.5); H, S1: both (1,.5)) and the
COVER-only predicted excursions. Output appended to C1_T40_output.txt"""
import sys, os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import check_C1_T40 as T
pairs = {"X": ((1.0, .5), (.3, .5)), "H": ((1.0, .5), (1.0, .5)), "S1": ((1.0, .5), (1.0, .5))}
out = ["\nLM2-tuned pairs (observed LM2: X -0.116, H +0.0235, S1 +0.025 nats):"]
for w, (gc, gt) in pairs.items():
    R = [r for r in T.rows if r["world"] == w]
    T2 = np.mean([r["tau2"] for r in R], 0); S2 = np.mean([r["noise"] for r in R], 0); M2 = np.mean([r["mu2"] for r in R], 0)
    t2 = np.array([T2[10:].sum(), T2[:10].sum()]); s2 = np.array([S2[10:].sum(), S2[:10].sum()]); mu2 = np.array([M2[10:].sum(), M2[:10].sum()])
    s = f"  {w:2s}:"
    for h in [0.3, 0.6, 1.0]:
        a = T.metric(h, t2, s2, mu2, "cover", *gc)[0] * T.DB; b = T.metric(h, t2, s2, mu2, "top", *gt)[0] * T.DB
        s += f" h={h}: {a - b:+.4f}"
    out.append(s); print(s, flush=True)
open(os.path.join(HERE, "C1_T40_output.txt"), "a").write("\n".join(out) + "\n")
