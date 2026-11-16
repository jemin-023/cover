"""prover-1: exploratory D.1-model numerics for METHOD_IDEAS I3 (curvature-saturated report, exact x) and I5
(cap at c x step-weighted median). Same scalar model and law as check_d1.py. Seeds >= 1000. Exploratory only."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from law import K, PI, TAU_EFF, configs
import check_d1 as D

TAU_INT = 15                      # integer tau for phi_tau when x > 1


def wmedian(vals, wts):
    o = np.argsort(vals); v = np.asarray(vals)[o]; w = np.asarray(wts, float)[o]
    cw = np.cumsum(w) / w.sum()
    return v[np.searchsorted(cw, 0.5)]


def table_m(arm, x):
    ps, As = [], []
    for p, rep in configs("COVER", range(K)):
        ps.append(p); ks = list(rep); piR = sum(PI[k] for k in ks)
        if arm == "COVER-sat":        # every report converted to a tau-step path average (exact curvature)
            f = np.array([D.phi(TAU_INT, x) for k in ks])
        elif arm == "COVER-wmed":     # cap at c x a-weighted median of |phi|
            f = np.array([D.phi(rep[k], x) for k in ks])
            cap = D.C * wmedian(np.abs(f), [rep[k] for k in ks])
            f = np.sign(f) * np.minimum(np.abs(f), cap)
        As.append(TAU_EFF * sum(PI[k] / piR * fk for k, fk in zip(ks, f)))
    return np.array(ps), np.array(As)


D.ARMS.update({"COVER-sat": None, "COVER-wmed": None})
_orig = D.table
D.table = lambda arm, x: table_m(arm, x) if arm in ("COVER-sat", "COVER-wmed") else _orig(arm, x)

if __name__ == "__main__":
    for x in [0.5, 1.0, 1.5]:
        row = []
        for arm in ["COVER-clip", "COVER-wmed", "COVER-sat", "FedNova-low"]:
            ps, As = D.table(arm, x); p = ps / ps.sum(); m = p @ As; v = p @ (As - m) ** 2
            row.append(arm + ": " + " ".join("b%.1f:%.2f" % (b, 2 * (1 - b * b) * m / ((1 + b) * v + (1 - b) * m * m))
                                             for b in [0, .5, .9]))
        print("eta_s* x=%.1f " % x, " | ".join(row))
    for x0 in [1.0, 1.5]:
        for arm in ["COVER-clip", "COVER-wmed", "COVER-sat"]:
            pex, med, _ = D.excursion(arm, x0, 1.0, 0.5, seed=1005)
            print(f"excursion x0={x0} {arm:<11} (1,.5): P(max>10)={pex:.4f} median|e_T|={med:.1e}")
