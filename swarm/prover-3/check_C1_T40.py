"""prover-3 C.1 at finite T (ALGO addendum items 6, 7): exact E[F_pi] trajectory (m0_exact.transient, model M0-lin,
H = h I per coordinate, decaying eta_t = 0.2/(1+t/20), T = 40, metric = mean of E F at t = 25,30,35,40) for COVER and
top-only, random-effects average done EXACTLY (excess is an even quadratic in the Gaussian offsets: E q = q(0) +
sum_i [q(sqrt(l_i) v_i) - q(0)]). Inputs per world: summed start-point tau2, noise, mu2 over top (10,11) and lower
(0-9) blocks (code/results/lm/tau_start.jsonl). Units: nats = D_b * per-coordinate excess, D_b = 8*(2304+768+768).
Output -> C1_T40_output.txt"""
import sys, os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from m0_exact import Inst, transient
from instances import GPT2
C = 0.703546; DB = 8 * (2304 + 768 + 768)
GRID = [(1.0, 0.0), (0.3, 0.5), (1.0, 0.5), (0.1, 0.9)]
lines = []
def log(s): print(s, flush=True); lines.append(s)
rows = [json.loads(l) for l in open(os.path.join(HERE, "../../code/results/lm/tau_start.jsonl"))]

def metric(h, t2, s2, mu2, arm, es, be):
    K = 5
    def q(Z, gbar):
        th = (gbar[None, :] + (Z - (Z @ GPT2["pi"])[:, None]).T) / h           # th_k = c0 + Gamma_k / h
        inst = Inst([h * np.eye(2)] * K, th, [np.diag(s2)] * K, GPT2["pi"], GPT2["p"], GPT2["q"], GPT2["s"],
                    GPT2["weak"], [[0], [1]], 0.2, es, be)
        tr = transient(inst, arm, 40, 0.2, 20, th0=np.zeros(2), lin=True, rho=C)[:, 0]
        return tr[[25, 30, 35, 40]].mean(), tr
    q0, tr0 = q(np.zeros((2, K)), np.zeros(2))
    tot = q0; curve = tr0.copy()
    for g in range(2):
        for k in range(K):
            Z = np.zeros((2, K)); Z[g, k] = np.sqrt(t2[g])
            v, tr = q(Z, np.zeros(2)); tot += v - q0; curve += tr - tr0
        gb = np.zeros(2); gb[g] = np.sqrt(mu2[g])
        v, tr = q(np.zeros((2, K)), gb); tot += v - q0; curve += tr - tr0
    return tot, curve

def main():
    for w in ["X", "H", "S1"]:
        R = [r for r in rows if r["world"] == w]
        T2 = np.mean([r["tau2"] for r in R], 0); S2 = np.mean([r["noise"] for r in R], 0); M2 = np.mean([r["mu2"] for r in R], 0)
        t2 = np.array([T2[10:].sum(), T2[:10].sum()]); s2 = np.array([S2[10:].sum(), S2[:10].sum()]); mu2 = np.array([M2[10:].sum(), M2[:10].sum()])
        for h in [0.3, 0.6, 1.0]:
            res = {}
            for arm in ["cover", "top"]:
                for es, be in GRID:
                    res[(arm, es, be)] = metric(h, t2, s2, mu2, arm, es, be)[0] * DB
            eq = {g: res[("cover",) + g] - res[("top",) + g] for g in GRID}
            bc = min(GRID, key=lambda g: res[("cover",) + g]); bt = min(GRID, key=lambda g: res[("top",) + g])
            log(f"{w:2s} h={h}: Delta(T=40, nats) at equal settings " + " ".join(f"{g}:{eq[g]:+.4f}" for g in GRID) +
                f" | tuned: COVER{bc} top{bt} Delta={res[('cover',)+bc]-res[('top',)+bt]:+.4f}"
                f" | top-only metric at its tuned {res[('top',)+bt]:.4f}")

if __name__ == "__main__":
    main()
    open(os.path.join(HERE, "C1_T40_output.txt"), "w").write("\n".join(lines) + "\n")
