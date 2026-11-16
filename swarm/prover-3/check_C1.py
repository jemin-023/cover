"""prover-3 check for C.1: (a) RE closed form == average of the exact M0-lin closed form over random-effects draws;
(b) GPT-2 participation coefficients (rho = 0.703546) and the crossover threshold; (c) Delta sign vs measured
tau2/sigma2 of worlds X/H/S1 (code/results/lm/tau_start.jsonl). Output -> C1_check_output.txt"""
import sys, os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from m0_exact import Inst, lin_closed_form, exact
from crossover import part_moments, re_excess, R_HB
from instances import GPT2, rand_psd
RHO = 0.703546
lines = []
def log(s): print(s, flush=True); lines.append(s)

# (a) RE formula vs mean over random-effect draws of the exact (deterministic-offset) closed form
rng = np.random.default_rng(1100)
dT, dB = 2, 3; d = dT + dB
H = rand_psd(rng, d, 0.5, 2.0, 0.7)
t2 = [0.7, 1.9]; s2 = [1.3, 0.6]
Sig = np.diag([s2[0]] * dT + [s2[1]] * dB)
groups = [list(range(dT)), list(range(dT, d))]
vals = {"cover": [], "top": []}
NDRAW = 4000
for i in range(NDRAW):
    Z = rng.standard_normal((d, 5)) * np.sqrt(np.array([t2[0]] * dT + [t2[1]] * dB))[:, None]
    Gam = Z - (Z @ GPT2["pi"])[:, None]
    th = np.linalg.solve(H, Gam).T + 0.3          # th_k = th_bar + H^-1 gamma_k
    inst = Inst([H] * 5, th, [Sig] * 5, GPT2["pi"], GPT2["p"], GPT2["q"], GPT2["s"], GPT2["weak"], groups,
                0.02, 0.3, 0.5)
    for arm in vals:
        vals[arm].append(lin_closed_form(inst, arm, rho=RHO)["excess"])
log("(a) RE closed form vs mean of exact M0-lin closed form over %d random-effect draws (d=2+3, coupled H, (.3,.5))" % NDRAW)
for arm in vals:
    v = np.array(vals[arm]); re, parts, pm = re_excess(inst, arm, t2, s2, H, rho=RHO)
    log(f"  {arm:5s}: RE formula {re:.6f} | draw mean {v.mean():.6f} +- {v.std(ddof=1)/np.sqrt(len(v)):.6f} | z {(v.mean()-re)/(v.std(ddof=1)/np.sqrt(len(v))):+.2f}")

# (b) GPT-2 participation coefficients
inst2 = Inst([np.eye(2)] * 5, np.zeros((5, 2)), [np.eye(2)] * 5, GPT2["pi"], GPT2["p"], GPT2["q"], GPT2["s"],
             GPT2["weak"], [[0], [1]], 0.02, 1.0, 0.5)
log("\n(b) GPT-2 participation law (rho=0.703546, p=(1,.9,.8,.6,.5), q=(0,.05,.1,.3,.3), s=(40,20,10,4,2)); g0=top, g1=lower")
pms = {}
for arm in ["cover", "top"]:
    pm = part_moments(inst2, arm, rho=RHO); pms[arm] = pm
    for g, nm in [(0, "top"), (1, "low")]:
        log(f"  {arm:5s} {nm}: nu={np.round(pm['nu'][g], 4)} ||nu-pi||^2={pm['bias'][g]:.5f} trC={pm['trC'][g]:.5f} V={pm['V'][g]:.5f} Pempty={pm['Pempty'][g]:.0e}")
c, t = pms["cover"], pms["top"]
dnu = t["bias"][1] - c["bias"][1]; dC = c["trC"][1] - t["trC"][1]
dVB = c["V"][1] - t["V"][1]; dVT = c["V"][0] - t["V"][0]
dnuT = c["bias"][0] - t["bias"][0]; dCT = c["trC"][0] - t["trC"][0]
log(f"  coefficients: delta_nu(low)={dnu:.5f}  delta_C(low)={dC:+.5f}  dV_low={dVB:+.5f}  dV_top={dVT:+.5f}"
    f"  d||nu-pi||^2_top={dnuT:+.2e} dtrC_top={dCT:+.2e}")
log("  Crossover (H = h I, per-coordinate, blocks share D_b): coverage pays iff")
log("    sum_low t2_l (R_HB*delta_nu - delta_C) > sum_low s2_l dV_low + sum_top s2_l dV_top + sum_top t2_l (R_HB d||nu-pi||^2_top + dtrC_top)")

# (c) worlds
rows = [json.loads(l) for l in open(os.path.join(HERE, "../../code/results/lm/tau_start.jsonl"))]
log("\n(c) measured start-point tau2_l, s2_l (per coordinate, per minibatch), mean over seeds, code/results/lm/tau_start.jsonl")
log("    world | sum_low t2/sum s2 | critical R_HB (coverage pays iff R_HB > R*) | Delta sign at R_HB = 2, 5, 20")
for w in ["X", "H", "S1"]:
    R = [r for r in rows if r["world"] == w]
    T2 = np.mean([r["tau2"] for r in R], 0); S2 = np.mean([r["noise"] for r in R], 0)
    lo, tp = slice(0, 10), slice(10, 12)
    # Delta(R) = A*R + B  with
    A = -T2[lo].sum() * dnu + T2[tp].sum() * dnuT
    B = T2[lo].sum() * dC + S2[lo].sum() * dVB + S2[tp].sum() * dVT + T2[tp].sum() * dCT
    Rstar = -B / A
    sg = ["COVER wins" if A * Rr + B < 0 else "top-only wins" for Rr in (2, 5, 20)]
    log(f"    {w:3s} | {T2[lo].sum()/S2.sum():.4f} | R* = {Rstar:.3f} | {sg}  (n={len(R)})")
log("  R_HB on the LM2 grid at alpha*h -> 0 is ~ 2(1-beta)/(alpha h (1+beta))... e.g. beta=.5: R_HB(alpha h=0.1)=" +
    f"{R_HB(0.1, .5):.2f}, (alpha h=1)={R_HB(1, .5):.2f}, (alpha h=2)={R_HB(2, .5):.2f}")
open(os.path.join(HERE, "C1_check_output.txt"), "w").write("\n".join(lines) + "\n")
