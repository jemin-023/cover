"""prover-3 C.4 at the code's horizon: exact E F_pi at t = 25,30,35,40 (mean; the code's metric), M0-lin, decaying
eta_t = 0.2/(1+t/20), theta_0 = 0, memories 0, every arm at its own best (eta_s, beta) of the LM2 grid.
Usage: check_C4_T40.py <instance-name>  (X, H, S1 at curvature h; ADV3, ADV03). Output -> C4_T40_<name>.txt"""
import sys, os, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from m0_exact import Inst
from instances import GPT2
from pp_engine import (Layout, quad_ops, transient, rule_code, rule_pp, rule_mifa, mifa_layout, pp_layout,
                       calibrated_weights)
from check_C4 import pw_weight_fn, cal_weight_fn, adv_instance
C = 0.703546
WEAK = [3, 4]; STRONG = [0, 1, 2]
GRID = [(1.0, 0.0), (0.3, 0.5), (1.0, 0.5), (0.1, 0.9)]
EPS = [0.1, 0.25, 0.5, 1.0]; GAM = [0.25, 0.5, 1.0]


def re_instance_h(world, h):
    rows = [json.loads(l) for l in open(os.path.join(HERE, "../../code/results/lm/tau_start.jsonl"))]
    R = [r for r in rows if r["world"] == world]
    T2 = np.mean([r["tau2"] for r in R], 0); S2 = np.mean([r["noise"] for r in R], 0); M2 = np.mean([r["mu2"] for r in R], 0)
    sc = S2[:10].sum()
    t2 = np.array([T2[10:].sum(), T2[:10].sum()]) / sc
    s2 = np.array([S2[10:].sum(), S2[:10].sum()]) / sc
    mu2 = np.array([M2[10:].sum(), M2[:10].sum()]) / sc
    d = 2
    inst = Inst([h * np.eye(d)] * 5, np.zeros((5, d)), [np.diag(s2)] * 5, GPT2["pi"], GPT2["p"], GPT2["q"], GPT2["s"],
                GPT2["weak"], [[0], [1]], 0.2, 1.0, 0.5)
    STT = (np.kron(np.eye(5), np.diag(t2)) + np.kron(np.ones((5, 5)), np.diag(mu2))) / h ** 2
    return inst, STT, t2, s2


def main(name):
    out = os.path.join(HERE, f"C4_T40_{name}.txt")
    lines = []
    def log(s):
        print(s, flush=True); lines.append(s); open(out, "w").write("\n".join(lines) + "\n")
    if name in ("X", "H", "S1"):
        inst0, STT, t2, s2 = re_instance_h(name, 0.6)
    elif name == "ADV3":
        inst0, STT, t2, s2 = adv_instance(3.0, 0.3)
    else:
        inst0, STT, t2, s2 = adv_instance(0.3, 0.3)
    lr0 = 0.2 if name in ("X", "H", "S1") else 0.19 / 15.2 / np.mean([inst0.H[k][0, 0] for k in range(5)]) * 3
    log(f"C.4 T=40 exact (M0-lin), instance {name}, lr0={lr0:.4f}, decay 20; metric = mean E F at t=25,30,35,40")
    lay0 = Layout(inst0, [])
    capC = [list(range(5)), list(range(5))]; capT = [list(range(5)), STRONG]
    csC = calibrated_weights(inst0, "cover", capC, rho=C); csT = calibrated_weights(inst0, "top", capT, rho=C)
    lmC, lmT = mifa_layout(inst0, capC), mifa_layout(inst0, capT)
    lp = pp_layout(inst0, WEAK)
    arms = {
        "COVER": (lay0, lambda j: rule_code(j, lay0), "cover", {}),
        "top-only": (lay0, lambda j: rule_code(j, lay0), "top", {}),
        "PW-top(oracle)": (lay0, lambda j: rule_code(j, lay0, pw_weight_fn(j, t2, s2)), "top", {}),
        "COVER-cal": (lay0, lambda j: rule_code(j, lay0, cal_weight_fn(j, csC)), "cover", {}),
        "top-cal": (lay0, lambda j: rule_code(j, lay0, cal_weight_fn(j, csT)), "top", {}),
        "MIFA-COVER": (lmC, lambda j: rule_mifa(j, lmC, capC), "cover", {}),
        "MIFA-top": (lmT, lambda j: rule_mifa(j, lmT, capT), "top", {}),
        "FedVARP-COVER": (lmC, lambda j: rule_mifa(j, lmC, capC, varp=True), "cover", {}),
        "FedVARP-top": (lmT, lambda j: rule_mifa(j, lmT, capT, varp=True), "top", {}),
    }
    for e in EPS:
        for g in GAM:
            arms[f"P&P eps={e} gam={g}"] = (lp, (lambda gg: (lambda j: rule_pp(j, lp, gg, WEAK)))(g), "ts", dict(lam=e))
    res = {}
    for an, (lay, rm, alloc, kw) in arms.items():
        t0 = time.time()
        vals = {}
        for es, be in GRID:
            inst = Inst(inst0.H, inst0.th, inst0.Sig, inst0.pi, inst0.p, inst0.q, inst0.s, inst0.weak,
                        inst0.groups, 0.2, es, be)
            at = quad_ops(inst, rm, lay, alloc, [STT], rho=C, **kw)
            tr = transient(inst, lay, at, STT, 40, lr0, 20)
            vals[(es, be)] = (tr[[25, 30, 35, 40]].mean(), tr)
        best = min(vals, key=lambda k: vals[k][0])
        res[an] = (vals[best][0], best, {k: v[0] for k, v in vals.items()})
        log(f"  {an:22s} tuned {vals[best][0]:.5f} at {best} | all: " +
            " ".join(f"{k}:{v[0]:.5f}" for k, v in vals.items()) + f" ({time.time()-t0:.0f}s)")
    base = {k: v for k, v in res.items() if not k.startswith("P&P") and "oracle" not in k}
    bb = min(base, key=lambda k: base[k][0])
    pp = {k: v for k, v in res.items() if k.startswith("P&P")}
    bp = min(pp, key=lambda k: pp[k][0])
    alo = {k: v for k, v in res.items() if not k.startswith("P&P")}
    bo = min(alo, key=lambda k: alo[k][0])
    log(f"VERDICT {name}: best P&P {bp} {pp[bp][0]:.5f} | best baseline {bb} {base[bb][0]:.5f} | ratio {pp[bp][0]/base[bb][0]:.3f}"
        f" | vs best incl. oracle {bo}: {pp[bp][0]/alo[bo][0]:.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
