"""prover-3 C.3: literal Monte-Carlo check of the precision-weighted method (PW) vs COVER and top-only FedNova.
M0 instances drawn from the random-effects model (common H = I, d = 2 top + 4 lower coords, GPT-2 participation law,
rho = 0.703546, (eta_s, beta) = (1, 0.9), alpha h = 0.19 -> R_HB = 1.0). lin=True: model M0-lin (the theorem's model);
lin=False: the real local-SGD path (drift, eta h s_0 = 0.5), outside the theorem. Output -> C3_mc_output.txt"""
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from m0_exact import Inst, exact
from m0_mc import simulate
from method import weight_lookup, evaluate
from instances import GPT2
from crossover import R_HB
C = 0.703546
lines = []
def log(s): print(s, flush=True); lines.append(s)
dT, dB = 2, 4; d = dT + dB
eta = 0.19 / 15.2
R = R_HB(0.19, 0.9)
log(f"R_HB = {R:.3f}")
for world, t2c, s2c in [("X-like", (0.05, 1.0), (0.1, 1.0)), ("S1-like", (0.0005, 0.013), (0.1, 1.0))]:
    rng = np.random.default_rng(1500)
    res = {a: [] for a in ["cover", "top", "PW", "cover-exact", "top-exact"]}
    t2 = np.array([t2c[0] * dT, t2c[1] * dB]); s2 = np.array([s2c[0] * dT, s2c[1] * dB])
    for draw in range(6):
        sd = np.sqrt(np.array([t2c[0]] * dT + [t2c[1]] * dB))
        Z = rng.standard_normal((d, 5)) * sd[:, None]
        Gam = Z - (Z @ GPT2["pi"])[:, None]
        th = Gam.T.copy()                                  # H = I
        Sig = np.diag([s2c[0]] * dT + [s2c[1]] * dB)
        inst = Inst([np.eye(d)] * 5, th, [Sig] * 5, GPT2["pi"], GPT2["p"], GPT2["q"], GPT2["s"], GPT2["weak"],
                    [list(range(dT)), list(range(dT, d))], eta, 1.0, 0.9)
        wf = weight_lookup(inst, "cover", t2, s2, R, rho=C)
        for lin in [True, False]:
            tag = "lin" if lin else "drift"
            a = simulate(inst, "cover", rho=C, chains=1000, burn=400, rounds=1500, seed=1600 + draw, lin=lin)
            b = simulate(inst, "top", rho=C, chains=1000, burn=400, rounds=1500, seed=1700 + draw, lin=lin)
            c = simulate(inst, "cover", rho=C, chains=1000, burn=400, rounds=1500, seed=1800 + draw, lin=lin, wfun=wf)
            log(f"  {world} draw {draw} {tag:5s}: COVER {a['mean']:.4f}+-{a['se']:.4f}  top {b['mean']:.4f}+-{b['se']:.4f}  PW {c['mean']:.4f}+-{c['se']:.4f}")
            res.setdefault(tag, []).append((a["mean"], b["mean"], c["mean"]))
    for tag in ["lin", "drift"]:
        A = np.array(res[tag])
        log(f"{world} {tag}: mean over draws COVER {A[:,0].mean():.4f} top {A[:,1].mean():.4f} PW {A[:,2].mean():.4f};"
            f" PW < min(COVER, top) in {(A[:,2] < A[:,:2].min(1)).sum()}/{len(A)} draws")
    ec = evaluate(inst, "cover", t2, s2, R, rho=C); et = evaluate(inst, "top", t2, s2, R)
    log(f"{world} RE-theory ratios to top-only: COVER {ec['J_uniform']/et['J_uniform']:.3f}  PW {ec['J_opt']/et['J_uniform']:.3f}")
open(os.path.join(HERE, "C3_mc_output.txt"), "w").write("\n".join(lines) + "\n")
