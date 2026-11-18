"""C.4 follow-up: 'P&P with full memory' = FedVARP / MIFA aggregator (all clients, all blocks) + probe allocation
(weak client: full-depth probe w.p. eps, else top-only s steps). T = 40 exact, M0-lin, tuned server grid.
Usage: check_C4_T40b.py <name>. Output -> C4_T40b_<name>.txt"""
import sys, os, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from m0_exact import Inst
from pp_engine import quad_ops, transient, rule_mifa, mifa_layout
from check_C4 import adv_instance
from check_C4_T40 import re_instance_h, GRID
C = 0.703546


def main(name):
    out = os.path.join(HERE, f"C4_T40b_{name}.txt"); lines = []
    def log(s):
        print(s, flush=True); lines.append(s); open(out, "w").write("\n".join(lines) + "\n")
    if name in ("X", "H", "S1"):
        inst0, STT, t2, s2 = re_instance_h(name, 0.6); lr0 = 0.2
    else:
        inst0, STT, t2, s2 = adv_instance(3.0 if name == "ADV3" else 0.3, 0.3)
        lr0 = 0.19 / 15.2 / np.mean([inst0.H[k][0, 0] for k in range(5)]) * 3
    capC = [list(range(5)), list(range(5))]; lm = mifa_layout(inst0, capC)
    log(f"C.4b T=40 exact (M0-lin) {name}: FedVARP/MIFA + probe allocation (eps)")
    for varp in [True, False]:
        for e in [0.1, 0.25, 0.5, 0.75]:
            vals = {}
            for es, be in GRID:
                inst = Inst(inst0.H, inst0.th, inst0.Sig, inst0.pi, inst0.p, inst0.q, inst0.s, inst0.weak,
                            inst0.groups, 0.2, es, be)
                at = quad_ops(inst, lambda j: rule_mifa(j, lm, capC, varp=varp), lm, "ts", [STT], rho=C, lam=e)
                vals[(es, be)] = transient(inst, lm, at, STT, 40, lr0, 20)[[25, 30, 35, 40]].mean()
            b = min(vals, key=vals.get)
            log(f"  {'FedVARP' if varp else 'MIFA'}-probe eps={e}: tuned {vals[b]:.5f} at {b} | " +
                " ".join(f"{k}:{v:.5f}" for k, v in vals.items()))


if __name__ == "__main__":
    main(sys.argv[1])
