"""prover-3 C.5 stationary check (exact, pp_engine): KOMA vs the C.4 arms on the C.4 instances.
Method configurations (KOMA, anchor, w ∝ K): eps in {0.1, 0.35, 1} x lam in {0.5, 2, 8, 32}  (12; P&P had 35);
ablations: smoothed FedVARP (no anchor) eps=1, lam in {2, 8}; baselines added: FedVARP + probe allocation eps in {.1,.35};
Theorem D: known-offset oracle (w ∝ n) exact and closed form, and KOMA eps=1 at lam = 128, 512 (approach to the floor).
Baselines/P&P values are the C.4 runs (same engine, same instance, same fixed server setting): parsed from
C4_check_output.txt. Usage: check_C5.py <case-index 0..13>. Output -> C5_stat_<case>.txt"""
import sys, os, re, time, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pp_engine import build, stationary, rule_mifa, mifa_layout, client_outcomes, _hb, _reporters
from c5_rule import rule_c5
from check_C4 import adv_instance, re_instance
C = 0.703546
CASES = [(lin, kind, arg) for lin in (True,) for kind, arg in
         [("ADV", (3.0, .3)), ("ADV", (.3, .3)), ("ADV", (3.0, 1.0)), ("RE", ("X", .02)), ("RE", ("X", .05)),
          ("RE", ("H", .02)), ("RE", ("H", .05)), ("RE", ("S1", .02)), ("RE", ("S1", .05))]] + \
        [(False, kind, arg) for kind, arg in [("ADV", (3.0, .3)), ("ADV", (.3, .3)), ("RE", ("X", .02)),
                                              ("RE", ("H", .02)), ("RE", ("S1", .02))]]


def rule_oracle(inst, lay):
    """known offsets: D_g = sum_R w_k (y_k - gamma_k), w ∝ n, gamma_k = P_g H_k (theta* - theta_k) (from Theta)."""
    Tst = np.linalg.solve(inst.Hpi, np.hstack([inst.pi[k] * inst.H[k] for k in range(inst.K)]))
    def F(Z, Y, cfg):
        b = Z.shape[1]; dirs = np.zeros((inst.d, b)); upd = []
        Th = np.vstack([lay.thk(Z, k) for k in range(inst.K)])
        ts = Tst @ Th
        for g, idx in enumerate(inst.groups):
            Rg = _reporters(cfg, g); upd.append(bool(Rg))
            if not Rg:
                continue
            n = np.array([float(cfg[k].n[g]) for k in Rg]); w = n / n.sum()
            dirs[idx] = sum(wi * (Y[k][idx] - (inst.H[k] @ (ts - lay.thk(Z, k)))[idx]) for wi, k in zip(w, Rg))
        th, m = _hb(inst, lay, Z, dirs, upd)
        return np.vstack([th, m])
    return F


def floor_closed_form(inst, s2, alloc, **kw):
    """Theorem D(i): (1/(2 h R_HB)) sum_g d_g sigma2_g E[1/N_g], H = hI, M0-lin, A9."""
    h = inst.H[0][0, 0]; a = inst.eta_s * inst.eta * inst.tau; b = inst.beta
    RHB = (1 - b) * (2 * (1 + b) - a * h) / (a * h * (1 + b))
    outs = [client_outcomes(inst, k, alloc, True, rho=C, **kw) for k in range(inst.K)]
    U = np.zeros(inst.G)
    for combo in itertools.product(*outs):
        pr = float(np.prod([c[0] for c in combo]))
        for g in range(inst.G):
            N = sum(c[1].n[g] for c in combo if c[1] is not None and g in c[1])
            U[g] += pr / N
    return sum(len(inst.groups[g]) * s2[g] * U[g] for g in range(inst.G)) / (2 * h * RHB), U


def main(ci):
    lin, kind, arg = CASES[ci]
    if kind == "ADV":
        inst, STT, t2, s2 = adv_instance(*arg); name = f"ADVERSARIAL lam0={arg[0]} sigma={arg[1]}"
    else:
        inst, STT, t2, s2 = re_instance(arg[0], arg[1], 1.0, 0.5); name = f"RE {arg[0]}-like"
    out = os.path.join(HERE, f"C5_stat_{ci:02d}.txt"); lines = []
    def log(s):
        print(s, flush=True); lines.append(s); open(out, "w").write("\n".join(lines) + "\n")
    tag = "M0-lin" if lin else "M0 drift"
    log(f"== {name} [{tag}] eta={inst.eta:.4f} (eta_s,beta)=({inst.eta_s},{inst.beta})")
    cap = [list(range(5)), list(range(5))]; lm = mifa_layout(inst, cap)
    def ev(rule, eps, lay=lm):
        t0 = time.time()
        alloc, kw = ("cover", {}) if eps == 1.0 else ("ts", dict(lam=eps))
        r = stationary(inst, lay, build(inst, rule, lay, alloc, lin=lin, STT_list=[STT], rho=C, **kw), STT)
        r["t"] = time.time() - t0
        return r
    res = {}
    def rec(key, r):
        res[key] = r
        log(f"   {key:28s} excess {r['excess']:.5f} (bias2 {r['bias2']:.2e}, var {r['var']:.5f}) rho2 {r['rho2']:.4f} ({r['t']:.0f}s)")
    for e in (1.0, 0.35, 0.1):
        for lam in (0.5, 2.0, 8.0, 32.0):
            rec(f"KOMA eps={e} lam={lam}", ev(rule_c5(inst, lm, lam, cap), e))
    for lam in (2.0, 8.0):
        rec(f"sFedVARP eps=1 lam={lam}", ev(rule_c5(inst, lm, lam, cap, anchor=False), 1.0))
    for e in (0.35, 0.1):
        rec(f"FedVARP-probe eps={e}", ev(rule_mifa(inst, lm, cap, varp=True), e))
    from pp_engine import Layout
    l0 = Layout(inst, [])
    rec("ORACLE known offsets (eps=1)", ev(rule_oracle(inst, l0), 1.0, l0))
    if kind == "RE" and lin:
        fl, U = floor_closed_form(inst, s2, "cover")
        log(f"   Theorem D(i) closed form floor (eps=1) {fl:.6f}  U^g={U}  (oracle exact above must match)")
        for lam in (128.0, 512.0):
            rec(f"KOMA eps=1 lam={lam}", ev(rule_c5(inst, lm, lam, cap), 1.0))
    # baselines from C.4
    base = {}; on = False
    for ln in open(os.path.join(HERE, "C4_check_output.txt")):
        if ln.startswith("=="):
            on = ln.startswith(f"== {name} [{tag}] eta={inst.eta:.4f}")
            continue
        m = re.match(r"\s+(\S.*?)\s+excess ([0-9.]+)", ln)
        if on and m:
            base[m.group(1)] = float(m.group(2))
    nonpp = {k: v for k, v in base.items() if not k.startswith("P&P") and "oracle" not in k}
    for k in res:
        if k.startswith("FedVARP-probe"):
            nonpp[k] = res[k]["excess"]
    bb = min(nonpp, key=nonpp.get); ppb = min((k for k in base if k.startswith("P&P")), key=base.get)
    koma = {k: v["excess"] for k, v in res.items() if k.startswith("KOMA") and "lam=128" not in k and "lam=512" not in k}
    bk = min(koma, key=koma.get)
    log(f"   VERDICT: best KOMA ({bk}) {koma[bk]:.5f} | best baseline {bb} {nonpp[bb]:.5f} ratio {koma[bk]/nonpp[bb]:.3f}"
        f" | vs top-only {koma[bk]/base['top-only']:.3f} | vs FedVARP-COVER {koma[bk]/base['FedVARP-COVER']:.3f}"
        f" | vs COVER {koma[bk]/base['COVER']:.3f} | vs best P&P ({ppb}) {koma[bk]/base[ppb]:.3f}")


if __name__ == "__main__":
    main(int(sys.argv[1]))
