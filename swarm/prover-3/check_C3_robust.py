"""C.3 robustness: true objective J(R, t2, s2) of PW weights computed with misspecified (R_hat, t2/s2 scaling).
GPT-2 law, COVER allocation, worlds X/H/S1 (measured t2, s2). Output -> C3_robust_output.txt"""
import sys, os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from m0_exact import Inst
from method import omega_law, optimal_weights, uniform_weights, J_of
from instances import GPT2
C = 0.703546
inst = Inst([np.eye(2)] * 5, np.zeros((5, 2)), [np.eye(2)] * 5, GPT2["pi"], GPT2["p"], GPT2["q"], GPT2["s"],
            GPT2["weak"], [[0], [1]], 0.02, 1.0, 0.5)
rows = [json.loads(l) for l in open(os.path.join(HERE, "../../code/results/lm/tau_start.jsonl"))]
lines = ["ratio J(PW with misspecified inputs) / min(J_COVER, J_top), true J; rows: true R_HB; cols: R_hat x (t2 scale)"]
lawc = omega_law(inst, "cover", rho=C); lawt = omega_law(inst, "top")
Pc = np.array([x[0] for x in lawc]); Nc = np.array([x[1] for x in lawc])
Pt = np.array([x[0] for x in lawt]); Nt = np.array([x[1] for x in lawt])
def Jtot(W, P, N, t2, s2, R):
    return sum(J_of(W[g], P, N, g, t2[g], s2[g], R, inst.pi)[0] for g in range(2))
for w in ["X", "H", "S1"]:
    Rr = [r for r in rows if r["world"] == w]
    T2 = np.mean([r["tau2"] for r in Rr], 0); S2 = np.mean([r["noise"] for r in Rr], 0)
    t2 = np.array([T2[10:].sum(), T2[:10].sum()]); s2 = np.array([S2[10:].sum(), S2[:10].sum()])
    lines.append(f"{w}:")
    for R in [0.5, 1.0, 3.0]:
        Jc = Jtot([uniform_weights(Nc, g, inst.pi) for g in range(2)], Pc, Nc, t2, s2, R)
        Jt = Jtot([uniform_weights(Nt, g, inst.pi) for g in range(2)], Pt, Nt, t2, s2, R)
        ref = min(Jc, Jt)
        cells = []
        for Rh in [0.5, 1.0, 3.0, 10.0]:
            for sc in [0.5, 1.0, 2.0]:
                W = [optimal_weights(Nc, Pc, g, sc * t2[g], s2[g], Rh, inst.pi)[0] for g in range(2)]
                cells.append(f"{Jtot(W, Pc, Nc, t2, s2, R)/ref:.3f}")
        lines.append(f"  R={R}: " + " ".join(cells))
lines.append("column order: (R_hat, t2 scale) = " + " ".join(f"({a},{b})" for a in [0.5, 1, 3, 10] for b in [0.5, 1, 2]))
print("\n".join(lines))
open(os.path.join(HERE, "C3_robust_output.txt"), "w").write("\n".join(lines) + "\n")
