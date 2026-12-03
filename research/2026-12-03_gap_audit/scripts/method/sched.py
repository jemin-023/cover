"""Pure-numpy replica of the GPT-2 schedule draws of fedlora_dc.run_ref / core.ServerLogic (no torch, no repo import)."""
import numpy as np
K, L, R, SEQ = 5, 12, 8, 128
TAU = np.array([40, 20, 10, 4, 2]); LOWEST = [0, 0, 0, 10, 10]
AVAIL = np.array([1.0, .9, .8, .6, .5]); MIDDROP = np.array([0, .05, .1, .3, .3])
def macs(full, seq=SEQ, d=768, vocab=50257, k=2):
    lin = 12 * d * d
    fwd_layer = lin + 2 * seq * d + R * (3 * d + d + d + d + d + 4 * d)
    bwd_layer = lin + 4 * seq * d + 2 * R * (3 * d + d + d + d + d + 4 * d)
    return L * fwd_layer + d * vocab + d * vocab + (L if full else k) * bwd_layer
C_RATIO = macs(False) / macs(True)
DEPART = {"L": (4, 0.375)}
def schedule(seed, T=40, world="X", arm="COVER", tau=TAU):
    """steps (T,K) as run_ref: arm COVER (weak full depth int(C*s+u)), FedNova/FedAvg-n (weak top-only s).
    Returns steps array (0 = no report) and lowest-layer array."""
    srng = np.random.default_rng(seed)
    present = srng.random((T, K)) < AVAIL
    drop, frac = srng.random((T, K)) < MIDDROP, srng.random((T, K))
    if world in DEPART:
        k, f = DEPART[world]; present[int(f * T):, k] = False
    U = np.random.default_rng([seed, 3]).random((T, K))
    st = np.zeros((T, K), int); low = np.zeros((T, K), int)
    for t in range(T):
        for k in range(K):
            if not present[t, k]: continue
            s, lw = int(tau[k]), LOWEST[k]
            if lw > 0 and arm == "COVER":
                s, lw = int(C_RATIO * tau[k] + U[t, k]), 0
            if s == 0: continue
            if drop[t, k]:
                s = int(frac[t, k] * s)
                if s == 0 or arm == "FedAvg-n": continue
            st[t, k] = s; low[t, k] = lw
    return st, low
