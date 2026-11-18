"""Independent cross-check of A2.M0 Thm 1 (prover-3's exact stationary solver) with the referee's own simulator of
fedlora.run semantics (m0_cover.py, written before seeing prover-3's code). Seeds >= 1000."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "prover-3")))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from instances import make
from m0_exact import exact
import m0_cover as R
for seed, kw in [(1001, dict(eta=0.02)), (1003, dict(eta=0.015, eta_s=0.3, beta=0.5))]:
    inst = make(seed, **kw)
    ex = exact(inst, "cover", rho=0.703546)
    pb = dict(L=2, m=1, top=1, H=inst.H, th=inst.th)
    sig = float(np.sqrt(inst.Sig[0][0, 0]))
    vals = []
    for c in range(40):
        out, _ = R.run(pb, "COVER", rho=0.703546, eta_s=inst.eta_s, beta=inst.beta, eta0=inst.eta, decay=1e12,
                       T=3000, sigma=sig, seed=5000 + c)
        vals.append(out[1000:].mean())
    v = np.array(vals)
    keys = [k for k in ex if "total" in k or k in ("E", "excess")]
    print(seed, {k: ex[k] for k in ex if np.isscalar(ex[k])}, f"referee MC {v.mean():.5f} +- {v.std(ddof=1)/np.sqrt(len(v)):.5f}")
