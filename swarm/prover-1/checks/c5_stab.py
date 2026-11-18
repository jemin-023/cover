"""prover-1 C.5-CONV (1): exact mean / mean-square stability thresholds eta_s* (largest server step with spectral radius
< 1) along a shared direction (x_k = x for all k), GPT-2 law, for COVER, FedNova lower block, and the memory family.
MS: rho(E[A (x) A]) < 1 on the augmented state (e, e_prev, u_1..u_K). Exact (enumeration), no randomness."""
import numpy as np
from c5_core import K, PI, threshold, p_rep

Prep = p_rep()
METHODS = [
    ("COVER", "cover", {}),
    ("COVER-ES", "cover", dict(norm="es")),
    ("FedNova-low", "cover", dict(arm="top", clients=(0, 1, 2))),
    ("MIFA g=1", "mem", dict(gamma=("one", None))),
    ("MIFA-ES g=1", "mem", dict(gamma=("one", None), norm="es")),
    ("mem g=a/(a+2)", "mem", dict(gamma=("kalman", 2.0))),
    ("mem g=a/(a+8)", "mem", dict(gamma=("kalman", 8.0))),
    ("mem g=.25", "mem", dict(gamma=("const", 0.25))),
    ("FedVARP", "vr", dict(gamma=("one", None), vr_w=PI / Prep)),
]
if __name__ == "__main__":
    print("eta_s* (mean / MS) by x = eta h and beta; hi = 6 means stable up to 6", flush=True)
    for x in [0.05, 0.12, 0.25, 0.5, 1.0, 1.5]:
        X = np.full(K, x)
        for name, meth, kw in METHODS:
            row = []
            for b in [0.0, 0.5, 0.9]:
                tm, _ = threshold(meth, X, b, "mean", hi=6.0, tol=2e-3, **kw)
                ts, _ = threshold(meth, X, b, "ms", hi=6.0, tol=2e-3, **kw)
                row.append(f"{tm:5.2f}/{ts:5.2f}")
            print(f"x={x:<5} {name:<15} b=0: {row[0]}  b=.5: {row[1]}  b=.9: {row[2]}", flush=True)
