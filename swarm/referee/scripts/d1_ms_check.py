"""Referee D.1 (b): independent recomputation of eta_s*(x,beta) from the exact round law (prover-3's step_sequences,
not prover-1's law.py) and an independent check of 'MS-stable iff eta_s < eta_s*' via the spectral radius of the exact
3x3 second-moment map of the scalar heavy ball with i.i.d. random gain."""
import sys, os, itertools, numpy as np
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../prover-3")))
from m0_exact import step_sequences
from instances import make
C = 0.703546; inst = make(1001)
def law(arm, clients):
    L = []
    for k in clients:
        lk = [(pr, sum(n for _, n in ph)) for pr, ph in step_sequences(inst, k, arm, rho=C)]
        if arm == "top" and k in (3, 4): lk = []
        lk.append((1 - sum(p for p, _ in lk), 0)); L.append(lk)
    return L
def gains(L, x, clip):
    out = []
    for combo in itertools.product(*L):
        pr = np.prod([c[0] for c in combo]); a = np.array([c[1] for c in combo if c[1] > 0])
        if pr <= 0 or len(a) == 0: continue
        ph = (1 - (1 - x) ** a) / a
        if clip: ph = np.minimum(ph, 2 * np.median(ph))
        out.append((pr, 15.2 * ph.mean()))
    p = np.array([o[0] for o in out]); A = np.array([o[1] for o in out]); p /= p.sum()
    return p, A
def radius(p, A, es, be):
    s = 1 + be - es * A
    M = np.array([[p @ s ** 2, -2 * be * (p @ s), be ** 2], [p @ s, -be, 0], [1, 0, 0]])
    return max(abs(np.linalg.eigvals(M)))
arms = {"COVER": ("cover", range(5), False), "COVER-clip": ("cover", range(5), True),
        "FedNova-low": ("top", range(5), False), "FedNova-low-clip": ("top", range(5), True)}
for nm, (arm, cl, clip) in arms.items():
    L = law(arm, cl)
    for x in (0.05, 0.25, 0.5, 1.0, 1.5):
        p, A = gains(L, x, clip); m1 = p @ A; v1 = p @ A ** 2 - m1 ** 2
        row = []
        for be in (0.0, 0.5, 0.9):
            es = 2 * (1 - be ** 2) * m1 / ((1 + be) * v1 + (1 - be) * m1 ** 2)
            mean_edge = 2 * (1 + be) / m1
            ok = radius(p, A, es * 0.999, be) < 1 < radius(p, A, es * 1.001, be)
            row.append(f"b={be}: {es:.2f} (mean edge {mean_edge:.2f}, iff-check {'OK' if ok else 'FAIL'})")
        print(f"{nm:16s} x={x}: " + " | ".join(row))
