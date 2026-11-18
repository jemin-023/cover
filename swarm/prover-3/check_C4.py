"""prover-3 C.4 decisive experiment: Probe-and-Predict vs mandatory baselines, EXACT stationary excess (pp_engine).
Instances: random-effects X/H/S1-like (common H = I, d = 1 top + 1 lower, measured start-point t2/s2 ratios; exact
RE average via S_TT = E[Theta Theta']) and the referee's adversarial curvature instance (deterministic).
Both M0-lin and exact M0 (local drift). GPT-2 participation law, rho = 0.703546.
Output -> C4_check_output.txt (appended per instance)."""
import sys, os, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from m0_exact import Inst
from instances import GPT2
from pp_engine import (Layout, build, stationary, rule_code, rule_pp, rule_mifa, mifa_layout, pp_layout,
                       calibrated_weights)
C = 0.703546
WEAK = [3, 4]; STRONG = [0, 1, 2]
OUT = os.path.join(HERE, "C4_check_output.txt")
EPS = [0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0]
GAM = [0.05, 0.1, 0.2, 0.5, 1.0]


def log(s):
    print(s, flush=True)
    with open(OUT, "a") as f:
        f.write(s + "\n")


def pw_weight_fn(inst, t2, s2):
    """CHORUS-memoryless / PW at R=1: w_k = h_k (lam + t2 pi_k), h_k = 1/(t2 + s2/n_k) (oracle t2, s2 per coord)."""
    def wf(g, Rg, cfg):
        h = np.array([1.0 / (t2[g] + s2[g] / cfg[k].n[g]) for k in Rg])
        p = inst.pi[Rg]
        lam = (1 - t2[g] * (h * p).sum()) / h.sum()
        return h * (lam + t2[g] * p)
    return wf


def cal_weight_fn(inst, cs):
    def wf(g, Rg, cfg):
        w = cs[g][Rg] * inst.pi[Rg]
        return w / w.sum()
    return wf


def run_instance(name, inst, STT, t2, s2, lin):
    res = {}
    t0 = time.time()
    lay0 = Layout(inst, [])
    def ev(lay, rule, alloc, **kw):
        ops = build(inst, rule, lay, alloc, lin=lin, STT_list=[STT], rho=C, **kw)
        return stationary(inst, lay, ops, STT)
    res["COVER"] = ev(lay0, rule_code(inst, lay0), "cover")
    res["top-only"] = ev(lay0, rule_code(inst, lay0), "top")
    res["PW-top(oracle)"] = ev(lay0, rule_code(inst, lay0, pw_weight_fn(inst, t2, s2)), "top")
    res["PW-COVER(oracle)"] = ev(lay0, rule_code(inst, lay0, pw_weight_fn(inst, t2, s2)), "cover")
    capC = [list(range(5)), list(range(5))]; capT = [list(range(5)), STRONG]
    res["COVER-cal"] = ev(lay0, rule_code(inst, lay0, cal_weight_fn(inst, calibrated_weights(inst, "cover", capC, rho=C))), "cover")
    res["top-cal"] = ev(lay0, rule_code(inst, lay0, cal_weight_fn(inst, calibrated_weights(inst, "top", capT, rho=C))), "top")
    for nm, cap, alloc in [("COVER", capC, "cover"), ("top", capT, "top")]:
        lm = mifa_layout(inst, cap)
        res[f"MIFA-{nm}"] = ev(lm, rule_mifa(inst, lm, cap), alloc)
        res[f"FedVARP-{nm}"] = ev(lm, rule_mifa(inst, lm, cap, varp=True), alloc)
    lp = pp_layout(inst, WEAK)
    grid = {}
    for e in EPS:
        for g in GAM:
            grid[(e, g)] = ev(lp, rule_pp(inst, lp, g, WEAK), "ts", lam=e)
    best = min(grid, key=lambda k: grid[k]["excess"])
    res[f"P&P best {best}"] = grid[best]
    res["P&P (0.2,0.2)"] = grid[(0.2, 0.2)]
    base = {k: v for k, v in res.items() if not k.startswith("P&P") and "oracle" not in k}
    bb = min(base, key=lambda k: base[k]["excess"])
    allb = {k: v for k, v in res.items() if not k.startswith("P&P")}
    bo = min(allb, key=lambda k: allb[k]["excess"])
    log(f"\n== {name} [{'M0-lin' if lin else 'M0 drift'}] eta={inst.eta:.4f} (eta_s,beta)=({inst.eta_s},{inst.beta}) ({time.time()-t0:.0f}s)")
    for k, v in sorted(res.items(), key=lambda kv: kv[1]["excess"]):
        log(f"   {k:22s} excess {v['excess']:.5f} (bias2 {v['bias2']:.5f}, var {v['var']:.5f})")
    pb = grid[best]["excess"]
    log(f"   VERDICT: P&P best / best non-oracle baseline ({bb}) = {pb / base[bb]['excess']:.3f};"
        f" / best incl. oracle ({bo}) = {pb / allb[bo]['excess']:.3f}; P&P(0.2,0.2)/best non-oracle = "
        f"{grid[(0.2, 0.2)]['excess'] / base[bb]['excess']:.3f}")
    log("   P&P grid (rows eps, cols gamma " + str(GAM) + "): " + "; ".join(
        f"{e}: " + " ".join(f"{grid[(e, g)]['excess']:.4f}" for g in GAM) for e in EPS))
    return res, grid


def re_instance(world, eta, eta_s, beta):
    rows = [json.loads(l) for l in open(os.path.join(HERE, "../../code/results/lm/tau_start.jsonl"))]
    R = [r for r in rows if r["world"] == world]
    T2 = np.mean([r["tau2"] for r in R], 0); S2 = np.mean([r["noise"] for r in R], 0)
    sc = S2[:10].sum()
    t2 = np.array([T2[10:].sum(), T2[:10].sum()]) / sc
    s2 = np.array([S2[10:].sum(), S2[:10].sum()]) / sc
    d = 2
    inst = Inst([np.eye(d)] * 5, np.zeros((5, d)), [np.diag(s2)] * 5, GPT2["pi"], GPT2["p"], GPT2["q"], GPT2["s"],
                GPT2["weak"], [[0], [1]], eta, eta_s, beta)
    STT = np.kron(np.eye(5), np.diag(t2))       # theta_k = zeta_k, Cov = diag(t2), independent clients
    return inst, STT, t2, s2


def adv_instance(lam0, sig, c=1.0):
    lam = np.array([lam0, 1.0, 1.0, 1.0, 1.0]); d = 2
    th = np.array([c / l * np.ones(d) for l in lam])
    eta = 0.19 / 15.2 / lam.mean()
    inst = Inst([l * np.eye(d) for l in lam], th, [sig ** 2 * np.eye(d)] * 5, GPT2["pi"], GPT2["p"], GPT2["q"],
                GPT2["s"], GPT2["weak"], [[0], [1]], eta, 1.0, 0.9)
    gam = np.array([inst.H[k] @ (inst.thstar - inst.th[k]) for k in range(5)])
    t2 = gam.var(0)                              # oracle per-coordinate heterogeneity at theta*
    return inst, np.outer(th.reshape(-1), th.reshape(-1)), t2, np.array([sig ** 2] * 2)


if __name__ == "__main__":
    open(OUT, "w").write("C.4 decisive experiment (prover-3). Exact stationary excess E F_pi - F*. Lower is better.\n"
                         "oracle = given the true t2, s2 (PW/CHORUS-memoryless weights at R=1).\n")
    for lin in [True, False]:
        for lam0, sig in [(3.0, 0.3), (0.3, 0.3), (3.0, 1.0)]:
            inst, STT, t2, s2 = adv_instance(lam0, sig)
            run_instance(f"ADVERSARIAL lam0={lam0} sigma={sig}", inst, STT, t2, s2, lin)
        for world in ["X", "H", "S1"]:
            for eta, es, be in [(0.02, 1.0, 0.5), (0.05, 1.0, 0.5)]:
                inst, STT, t2, s2 = re_instance(world, eta, es, be)
                run_instance(f"RE {world}-like", inst, STT, t2, s2, lin)
