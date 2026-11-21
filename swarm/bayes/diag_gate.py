"""diag_gate.py -- share of worlds in which gate G2 (WGATE_10_0.07) chose random-effects weights, and the tau2_hat
quantiles at the decision round, at each world's tuned (eta_s, beta) from exp1_gate_baw.out."""
import warnings; warnings.filterwarnings("ignore")
from bsim import *
cases = [("X", .6, 0, (0.075, .5)), ("H", .6, 0, (0.075, .5)), ("S1", .6, 0, (0.1, .5)), ("S1", .2, 0, (0.2, .5)),
         ("S1", .6, .7, (0.15, 0.0)), ("H", .6, .7, (0.15, 0.0)), ("X", .2, 0, (0.2, .5)), ("H", .2, 0, (0.05, .8))]
for wn, h, hh, (es, be) in cases:
    r, c = make_bdfc(0.05, "bma", pool=True, wgate=(10, 0.07))
    x = run(World2(wn, 300, 6000, h=h, hhet=hh, D=16), r, eta_s=es, beta=be, seed=6001, corr=c)
    st = x["state"]
    print(f"{wn:2s} h={h} hhet={hh}: RE chosen in {st['wg'].mean():.2f} of worlds; tau2_hat 10/50/90% "
          f"{np.round(np.percentile(st['wg_tau2'], [10, 50, 90]), 4)}  true tau2_low {WORLDS[wn]['t2'][1]}")
