"""prover-3 C.2: equal-compute split curves in M0-lin-RE with the GPT-2 participation law.
Objective (H = h I, per coordinate, common factor D_b*kappa/(2(1+beta)-alpha h) dropped):
   Obj = sum_l t2_l [R_HB ||nu^g(l) - pi||^2 + trC^g(l)] + s2_l V^g(l)
mix(rho): weak runs floor(rho s+u) full-depth then floor((1-rho/c) s+u') top-only steps (c = 0.703546), per-block
normalisers; ts(lam): a COVER round w.p. lam else a top-only round. rho = c / lam = 1 is COVER; rho = 0 / lam = 0 is
top-only FedNova. Output -> C2_check_output.txt"""
import sys, os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from m0_exact import Inst
from crossover import part_moments
from instances import GPT2
C = 0.703546
lines = []
def log(s): print(s, flush=True); lines.append(s)
inst = Inst([np.eye(2)] * 5, np.zeros((5, 2)), [np.eye(2)] * 5, GPT2["pi"], GPT2["p"], GPT2["q"], GPT2["s"],
            GPT2["weak"], [[0], [1]], 0.02, 1.0, 0.5)
rows = [json.loads(l) for l in open(os.path.join(HERE, "../../code/results/lm/tau_start.jsonl"))]
W = {}
for w in ["X", "H", "S1"]:
    R = [r for r in rows if r["world"] == w]
    T2 = np.mean([r["tau2"] for r in R], 0); S2 = np.mean([r["noise"] for r in R], 0)
    W[w] = (np.array([T2[10:].sum(), T2[:10].sum()]), np.array([S2[10:].sum(), S2[:10].sum()]))

def obj(pm, t2, s2, R):
    return sum(t2[g] * (R * pm["bias"][g] + pm["trC"][g]) + s2[g] * pm["V"][g] for g in range(2))

rhos = np.round(np.linspace(0, C, 15), 4)
lams = np.linspace(0, 1, 11)
PM_mix = {r: part_moments(inst, "mix", rho=float(r), cost=C) for r in rhos}
PM_ts = {l: part_moments(inst, "ts", rho=C, lam=float(l)) for l in lams}
PM_cov = part_moments(inst, "cover", rho=C); PM_top = part_moments(inst, "top")
log("consistency: mix(rho=c) == cover: |V diff| = %.2e ; mix(rho=0) == top: |V diff| = %.2e" % (
    abs(PM_mix[rhos[-1]]["V"] - PM_cov["V"]).max(), abs(PM_mix[0.0]["V"] - PM_top["V"]).max()))
for w, (t2, s2) in W.items():
    for R in [0.5, 0.8, 1.2, 3.0]:
        o = np.array([obj(PM_mix[r], t2, s2, R) for r in rhos])
        ot = np.array([obj(PM_ts[l], t2, s2, R) for l in lams])
        ref = obj(PM_top, t2, s2, R)
        log(f"{w:2s} R_HB={R:3.1f} | mix: argmin rho={rhos[o.argmin()]:.3f}, Obj/Obj_top = " +
            " ".join(f"{v:.3f}" for v in o / ref) + f" | ts: argmin lam={lams[ot.argmin()]:.1f}, " + " ".join(f"{v:.3f}" for v in ot / ref))
log("rho grid: " + " ".join(f"{r:.3f}" for r in rhos))
# relaxation closed form rho* = 1/(kc + sqrt(kc B/A)),  B/A = S2_top/S2_low
kc = (1 - C) / C
for w, (t2, s2) in W.items():
    ba = s2[0] / s2[1]
    log(f"relaxation {w}: S2_top/S2_low = {ba:.4f}; rho*_unc = {1/(kc + np.sqrt(kc*ba)):.3f} (> c={C:.3f} => pure COVER optimal on [1/2, c]); "
        f"criterion B/A <= c/(1-c) = {C/(1-C):.3f}")
open(os.path.join(HERE, "C2_check_output.txt"), "w").write("\n".join(lines) + "\n")
