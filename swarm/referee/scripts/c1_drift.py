"""Referee C.1-T40 under local drift: prover-3's check_C1_T40.metric re-run with lin=False (exact M0, drift) instead of
M0-lin, same RE averaging, same nats scaling (D_b = 30720, illustrative). Also widens the server grid.
Usage: c1_drift.py <world> <h>"""
import sys, os, json, time, numpy as np
P3 = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../prover-3")); sys.path.insert(0, P3)
import m0_exact
from m0_exact import Inst
from instances import GPT2
C = 0.703546; DB = 8 * (2304 + 768 + 768)
GRID = [(1.0, 0.0), (0.3, 0.5), (1.0, 0.5), (0.1, 0.9), (0.15, 0.5), (0.075, 0.5)]
rows = [json.loads(l) for l in open(os.path.join(P3, "../../code/results/lm/tau_start.jsonl"))]
def metric(h, t2, s2, mu2, arm, es, be, lin):
    K = 5
    def q(Z, gbar):
        th = (gbar[None, :] + (Z - (Z @ GPT2["pi"])[:, None]).T) / h
        inst = Inst([h * np.eye(2)] * K, th, [np.diag(s2)] * K, GPT2["pi"], GPT2["p"], GPT2["q"], GPT2["s"],
                    GPT2["weak"], [[0], [1]], 0.2, es, be)
        tr = m0_exact.transient(inst, arm, 40, 0.2, 20, th0=np.zeros(2), lin=lin, rho=C)[:, 0]
        return tr[[25, 30, 35, 40]].mean()
    q0 = q(np.zeros((2, K)), np.zeros(2)); tot = q0
    for g in range(2):
        for k in range(K):
            Z = np.zeros((2, K)); Z[g, k] = np.sqrt(t2[g]); tot += q(Z, np.zeros(2)) - q0
        gb = np.zeros(2); gb[g] = np.sqrt(mu2[g]); tot += q(np.zeros((2, K)), gb) - q0
    return tot * DB
w, h = sys.argv[1], float(sys.argv[2])
R = [r for r in rows if r["world"] == w]
T2 = np.mean([r["tau2"] for r in R], 0); S2 = np.mean([r["noise"] for r in R], 0); M2 = np.mean([r["mu2"] for r in R], 0)
t2 = np.array([T2[10:].sum(), T2[:10].sum()]); s2 = np.array([S2[10:].sum(), S2[:10].sum()]); mu2 = np.array([M2[10:].sum(), M2[:10].sum()])
out = []
for lin in (True, False):
    res = {}
    for arm in ("cover", "top"):
        for g in GRID:
            res[(arm,) + g] = metric(h, t2, s2, mu2, arm, *g, lin)
    bc = min(GRID, key=lambda g: res[("cover",) + g]); bt = min(GRID, key=lambda g: res[("top",) + g])
    b4c = min(GRID[:4], key=lambda g: res[("cover",) + g]); b4t = min(GRID[:4], key=lambda g: res[("top",) + g])
    lm2 = (res[("cover", 1.0, 0.5)] - res[("top", 0.3, 0.5)]) if w == "X" else (res[("cover", 1.0, 0.5)] - res[("top", 1.0, 0.5)])
    print(f"{w:2s} h={h} {'M0-lin' if lin else 'M0-drift'}: tuned(4pt) Delta={res[('cover',)+b4c]-res[('top',)+b4t]:+.4f} "
          f"[COVER{b4c} top{b4t}] | tuned(6pt) Delta={res[('cover',)+bc]-res[('top',)+bt]:+.4f} [COVER{bc} top{bt}] | "
          f"LM2 pair Delta={lm2:+.4f} | equal (1,.5) {res[('cover',1.0,0.5)]-res[('top',1.0,0.5)]:+.4f} "
          f"| (0.3,.5) {res[('cover',0.3,0.5)]-res[('top',0.3,0.5)]:+.4f}", flush=True)
