"""Referee C.4 audit: wider server grid + missing/fairer arms, exact T=40 M0-lin via prover-3's pp_engine
(validated against the referee's literal MC, c4_mc_check.out). Usage: c4_grid.py <X|H|S1|ADV3|ADV03>"""
import sys, os, time, numpy as np
P3 = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../prover-3")); sys.path.insert(0, P3)
from m0_exact import Inst
from pp_engine import Layout, quad_ops, transient, rule_code, rule_pp, rule_mifa, mifa_layout, pp_layout, _hb, _reporters, calibrated_weights
from check_C4 import pw_weight_fn, cal_weight_fn, adv_instance
from check_C4_T40 import re_instance_h
C = 0.703546; WEAK = [3, 4]; STRONG = [0, 1, 2]
GRID = [(0.3, 0.5), (0.15, 0.5), (0.2, 0.5), (0.45, 0.0), (0.1, 0.7)]
if os.environ.get("C4GRID"): GRID = eval(os.environ["C4GRID"])
ARMS = os.environ.get("C4ARMS")
TAG = os.environ.get("C4TAG", "")

def rule_mifa_ema(inst, lay, capable, gamma):
    """MIFA with EMA memory (same smoothing knob P&P has), all clients, all groups."""
    def F(Z, Y, cfg):
        b = Z.shape[1]; dirs = np.zeros((inst.d, b)); upd = []; newmem = {}
        for g, idx in enumerate(inst.groups):
            Cg = capable[g]; Rg = _reporters(cfg, g); upd.append(bool(Rg))
            pc = inst.pi[Cg] / inst.pi[Cg].sum()
            old = {k: Z[lay.mem[f"y{k}_{g}"]] for k in Cg}
            new = {k: ((1 - gamma) * old[k] + gamma * Y[k][idx] if k in Rg else old[k]) for k in Cg}
            dirs[idx] = sum(p * new[k] for p, k in zip(pc, Cg))
            for k in Cg:
                newmem[(k, g)] = new[k]
        th, m = _hb(inst, lay, Z, dirs, upd)
        return np.vstack([th, m] + [newmem[(k, g)] for g in range(inst.G) for k in capable[g]])
    return F

name = sys.argv[1]
if name in ("X", "H", "S1"):
    inst0, STT, t2, s2 = re_instance_h(name, 0.6); lr0 = 0.2
else:
    inst0, STT, t2, s2 = adv_instance(3.0 if name == "ADV3" else 0.3, 0.3)
    lr0 = 0.19 / 15.2 / np.mean([inst0.H[k][0, 0] for k in range(5)]) * 3
lay0 = Layout(inst0, []); capC = [list(range(5))] * 2; capT = [list(range(5)), STRONG]
lmC, lmT = mifa_layout(inst0, capC), mifa_layout(inst0, capT); lp = pp_layout(inst0, WEAK)
csC = calibrated_weights(inst0, "cover", capC, rho=C)
arms = {
 "COVER": (lay0, lambda j: rule_code(j, lay0), "cover", {}),
 "top-only": (lay0, lambda j: rule_code(j, lay0), "top", {}),
 "COVER-cal": (lay0, lambda j: rule_code(j, lay0, cal_weight_fn(j, csC)), "cover", {}),
 "PW-COVER(oracle)": (lay0, lambda j: rule_code(j, lay0, pw_weight_fn(j, t2, s2)), "cover", {}),
 "PW-top(oracle)": (lay0, lambda j: rule_code(j, lay0, pw_weight_fn(j, t2, s2)), "top", {}),
 "FedVARP-COVER": (lmC, lambda j: rule_mifa(j, lmC, capC, varp=True), "cover", {}),
 "FedVARP-top": (lmT, lambda j: rule_mifa(j, lmT, capT, varp=True), "top", {}),
 "MIFA-EMA.25-COVER": (lmC, lambda j: rule_mifa_ema(j, lmC, capC, .25), "cover", {}),
 "MIFA-EMA.25-top": (lmT, lambda j: rule_mifa_ema(j, lmT, capT, .25), "top", {}),
}
pps = [(1.0, .25), (1.0, .1), (.5, .25), (1.0, .5)]
if name == "S1":
    pps += [(.05, .25), (0.0, .25)]
for e, g in pps:
    pass
for e, g in pps:
    arms[f"P&P eps={e} gam={g}"] = (lp, (lambda gg: (lambda j: rule_pp(j, lp, gg, WEAK)))(g), "ts", dict(lam=e))
if ARMS: arms = {k: v for k, v in arms.items() if k in ARMS.split(";")}
out = os.path.join(os.path.dirname(__file__), f"c4_grid{TAG}_{name}.out"); lines = []
def log(s):
    print(s, flush=True); lines.append(s); open(out, "w").write("\n".join(lines) + "\n")
log(f"referee c4_grid {name}: exact T=40 M0-lin, metric mean E F at t=25,30,35,40; grid {GRID}")
res = {}
for an, (lay, rm, alloc, kw) in arms.items():
    t0 = time.time(); vals = {}
    for es, be in GRID:
        inst = Inst(inst0.H, inst0.th, inst0.Sig, inst0.pi, inst0.p, inst0.q, inst0.s, inst0.weak, inst0.groups, 0.2, es, be)
        at = quad_ops(inst, rm, lay, alloc, [STT], rho=C, **kw)
        vals[(es, be)] = transient(inst, lay, at, STT, 40, lr0, 20)[[25, 30, 35, 40]].mean()
    b = min(vals, key=vals.get); res[an] = vals[b]
    log(f"  {an:22s} tuned {vals[b]:.5f} at {b} | " + " ".join(f"{k}:{v:.5f}" for k, v in vals.items()) + f" ({time.time()-t0:.0f}s)")
base = {k: v for k, v in res.items() if not k.startswith("P&P") and "oracle" not in k}
bb = min(base, key=base.get); pp = {k: v for k, v in res.items() if k.startswith("P&P")}; bp = min(pp, key=pp.get)
log(f"VERDICT {name}: best P&P {bp} {pp[bp]:.5f} | best non-oracle baseline {bb} {base[bb]:.5f} | ratio {pp[bp]/base[bb]:.3f}")
