"""prover-3 C.3: optimal-weight method vs COVER and top-only in M0-lin-RE with the GPT-2 participation law.
(a) optimality check: random feasible perturbations of w* never decrease J; uniform weights reproduce crossover.Obj.
(b) table over worlds X/H/S1 (measured t2/s2) and R_HB. Output -> C3_check_output.txt"""
import sys, os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from m0_exact import Inst
from crossover import part_moments
from method import omega_law, evaluate, J_of, uniform_weights, optimal_weights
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
# (a)
rng = np.random.default_rng(1400)
t2, s2 = W["X"]
for arm in ["cover", "top"]:
    ev = evaluate(inst, arm, t2, s2, 1.0, rho=C)
    pm = part_moments(inst, arm, rho=C)
    obj = sum(t2[g] * (1.0 * pm["bias"][g] + pm["trC"][g]) + s2[g] * pm["V"][g] for g in range(2))
    P, N = ev["P"], ev["N"]
    worst = np.inf
    for g in range(2):
        Wo = ev["W"][g]; Jo, _ = J_of(Wo, P, N, g, t2[g], s2[g], 1.0, inst.pi)
        rep = N[:, :, g] > 0
        for _ in range(200):
            D = rng.standard_normal(Wo.shape) * rep
            D = D - rep * (D.sum(1, keepdims=True) / np.maximum(rep.sum(1, keepdims=True), 1))   # keep sum = 1
            Jp, _ = J_of(Wo + 1e-2 * D, P, N, g, t2[g], s2[g], 1.0, inst.pi)
            worst = min(worst, Jp - Jo)
    log(f"(a) {arm}: J_uniform {ev['J_uniform']:.4e} == crossover Obj {obj:.4e} (rel {abs(ev['J_uniform']/obj-1):.1e});"
        f" min over 400 feasible perturbations of J(w*+D)-J(w*) = {worst:+.3e} (>= 0 expected)")
# (b)
log("\n(b) normalised stationary objective J (lower is better), ratio to top-only FedNova (uniform weights)")
log("world R_HB | COVER | OPT-w full | OPT-w top-only alloc | best(OPT) | regret-free? ")
for w, (t2, s2) in W.items():
    for R in [0.5, 0.8, 1.2, 3.0, 10.0]:
        ec = evaluate(inst, "cover", t2, s2, R, rho=C); et = evaluate(inst, "top", t2, s2, R)
        ref = et["J_uniform"]
        best = min(ec["J_opt"], et["J_opt"])
        log(f"{w:2s} {R:4.1f} | {ec['J_uniform']/ref:.3f} | {ec['J_opt']/ref:.3f} | {et['J_opt']/ref:.3f} | {best/ref:.3f} |"
            f" {best <= min(ec['J_uniform'], ref) + 1e-15}")
# weights illustration
ec = evaluate(inst, "cover", *W["S1"], 1.0, rho=C)
P, N = ec["P"], ec["N"]
i = np.argmax(P * ((N[:, :, 1] > 0).all(1)))
log(f"\nexample omega (all report lower, prob {P[i]:.4f}), steps {N[i,:,1]}: S1 opt lower weights {np.round(ec['W'][1][i],3)}")
ec = evaluate(inst, "cover", *W["X"], 1.0, rho=C)
log(f"   same omega, X opt lower weights {np.round(ec['W'][1][i],3)}; uniform = 0.2 each")
open(os.path.join(HERE, "C3_check_output.txt"), "w").write("\n".join(lines) + "\n")
