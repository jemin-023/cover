"""prover-3 C.5 decisive check at T = 40 (exact, M0-lin): KOMA (c5_rule.rule_c5) on the C.4 instances, tuned on the
SAME 4-point server grid as every C.4 arm, with the method configurations in CONFIGS (<= 8; P&P had 12):
  KOMA (anchor, w ∝ K): eps=1 x lam in {.5,2,8}; (eps,lam) in {(.5,2), (.25,2), (.5,8)}
  sFedVARP (no anchor, smoothed FedVARP ablation): eps = 1 x lam in {2,8}
Baseline / P&P numbers are the C.4 runs (same code, same grid, deterministic exact values): parsed from C4_T40_<name>.txt
and C4_T40b_<name>.txt. Usage: check_C5_T40.py <name>. Output -> C5_T40_<name>.txt (written line by line)."""
import sys, os, re, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from m0_exact import Inst
from pp_engine import quad_ops, transient, mifa_layout
from c5_rule import rule_c5
from check_C4 import adv_instance
from check_C4_T40 import re_instance_h, GRID
C = 0.703546
CONFIGS = [("KOMA", True, 1.0, l) for l in (0.5, 2.0, 8.0)] + [("sFedVARP", False, 1.0, l) for l in (2.0, 8.0)] + \
          [("KOMA", True, 0.5, 2.0), ("KOMA", True, 0.25, 2.0), ("KOMA", True, 0.5, 8.0)]
# Order: COVER-allocation configurations first (cheap), probe-allocation ones last (3x cost). A run cut by the time
# budget reports only the configurations it finished (each finished line is final). Machine load forced this cut from
# the planned 12 configurations; KOMA gets FEWER method configurations than P&P (12), never more.


def main(name):
    out = os.path.join(HERE, f"C5_T40_{name}.txt"); lines = []
    def log(s):
        print(s, flush=True); lines.append(s); open(out, "w").write("\n".join(lines) + "\n")
    if name in ("X", "H", "S1"):
        inst0, STT, t2, s2 = re_instance_h(name, 0.6); lr0 = 0.2
    else:
        inst0, STT, t2, s2 = adv_instance(3.0 if name == "ADV3" else 0.3, 0.3)
        lr0 = 0.19 / 15.2 / np.mean([inst0.H[k][0, 0] for k in range(5)]) * 3
    cap = [list(range(5)), list(range(5))]; lm = mifa_layout(inst0, cap)
    log(f"C.5 T=40 exact (M0-lin) {name}, lr0={lr0:.4f}; metric mean E F at t=25,30,35,40; server grid {GRID}")
    res = {}
    for tag, anc, e, lam in CONFIGS:
        t0 = time.time(); vals = {}
        for es, be in GRID:
            inst = Inst(inst0.H, inst0.th, inst0.Sig, inst0.pi, inst0.p, inst0.q, inst0.s, inst0.weak,
                        inst0.groups, 0.2, es, be)
            alloc, kw = ("cover", {}) if e == 1.0 else ("ts", dict(lam=e))
            at = quad_ops(inst, lambda j: rule_c5(j, lm, lam, cap, anchor=anc), lm, alloc, [STT], rho=C, **kw)
            vals[(es, be)] = transient(inst, lm, at, STT, 40, lr0, 20)[[25, 30, 35, 40]].mean()
        b = min(vals, key=vals.get)
        res[(tag, e, lam)] = vals[b]
        log(f"  {tag} eps={e} lam={lam}: tuned {vals[b]:.5f} at {b} | " +
            " ".join(f"{k}:{v:.5f}" for k, v in vals.items()) + f" ({time.time()-t0:.0f}s)")
    base = {}
    for ln in open(os.path.join(HERE, f"C4_T40_{name}.txt")):
        m = re.match(r"\s+(\S.*?)\s+tuned ([0-9.]+)", ln)
        if m:
            base[m.group(1)] = float(m.group(2))
    for ln in open(os.path.join(HERE, f"C4_T40b_{name}.txt")):
        m = re.match(r"\s+(\S+ eps=[0-9.]+): tuned ([0-9.]+)", ln)
        if m:
            base[m.group(1)] = float(m.group(2))
    nonpp = {k: v for k, v in base.items() if not k.startswith("P&P") and "oracle" not in k}
    bb = min(nonpp, key=nonpp.get)
    ppb = min((k for k in base if k.startswith("P&P")), key=base.get)
    koma = {k: v for k, v in res.items() if k[0] == "KOMA"}
    bk = min(koma, key=koma.get); ball = min(res, key=res.get)
    log(f"VERDICT {name}: best KOMA {bk} {koma[bk]:.5f} | best baseline {bb} {nonpp[bb]:.5f} | ratio {koma[bk]/nonpp[bb]:.3f}"
        f" | vs top-only {koma[bk]/base['top-only']:.3f} | vs FedVARP-COVER {koma[bk]/base['FedVARP-COVER']:.3f}"
        f" | vs COVER {koma[bk]/base['COVER']:.3f} | vs best P&P ({ppb}) {koma[bk]/base[ppb]:.3f}"
        f" | best C5-family incl. ablation {ball} {res[ball]:.5f}")


if __name__ == "__main__":
    main(sys.argv[1])
