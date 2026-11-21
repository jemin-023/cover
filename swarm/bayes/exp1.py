"""exp1.py -- one tuned arm in one world.  Usage: exp1.py WORLD h hhet lr0 D S ARM [t2scale]
Every arm gets the same (eta_s, beta) grid (bsim.GRID, 30 points); world seed 6000, run seed 6001 (exploratory).
Prints one line: tag | arm | best metric ± se @ (eta_s, beta) [EDGE if the optimum sits on the eta_s grid edge]."""
import sys, warnings
warnings.filterwarnings("ignore")
from bsim import *

wn, h, hhet, lr0, D, S, arm = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), \
    int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
t2s = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0
import os
WSEED = int(os.environ.get("BSEED", "6000"))          # world seed; run seed = WSEED + 1 (fresh-seed replication)
mk = lambda: World2(wn, S, WSEED, h=h, hhet=hhet, D=D, t2scale=t2s)

ARMS = {
    "COVER": lambda: (rule_cover, dict()),
    "TOP": lambda: (rule_cover, dict(alloc="top")),
    "COVERW": lambda: ((lambda ctx: qsim.rule_cover_w(ctx, 1.0)), dict()),      # fixed sample weights pi_k a_k
    "DFCW": lambda: (lambda rc: (rc[0], dict(corr=rc[1])))(make_bdfc_w()),          # BMA-pool DFC + sample weights
    "EBDFC": lambda: (lambda rc: (rc[0], dict(corr=rc[1])))(make_bdfc(0.05, "dl")),
    "EBDFC-pool": lambda: (lambda rc: (rc[0], dict(corr=rc[1])))(make_bdfc(0.05, "dl", pool=True)),
    "EBDFC-oracle": lambda: (lambda rc: (rc[0], dict(corr=rc[1])))(make_bdfc(0.05, "oracle")),
    "BMA": lambda: (lambda rc: (rc[0], dict(corr=rc[1])))(make_bdfc(0.05, "bma")),
    "BMA-pool": lambda: (lambda rc: (rc[0], dict(corr=rc[1])))(make_bdfc(0.05, "bma", pool=True)),
    "HB-pool": lambda: (lambda rc: (rc[0], dict(corr=rc[1])))(make_bdfc(0.05, "hb", pool=True)),
    "EBDFC-RE": lambda: (lambda rc: (rc[0], dict(corr=rc[1])))(make_bdfc(0.05, "dl", weights="re")),
    "EBDFC-RE-pool": lambda: (lambda rc: (rc[0], dict(corr=rc[1])))(make_bdfc(0.05, "dl", pool=True, weights="re")),
    "BMA-RE-pool": lambda: (lambda rc: (rc[0], dict(corr=rc[1])))(make_bdfc(0.05, "bma", pool=True, weights="re")),
    "EBDFC-top": lambda: (lambda rc: (rc[0], dict(corr=rc[1], alloc="top")))(make_bdfc(0.05, "dl")),
    "BMA-pool-top": lambda: (lambda rc: (rc[0], dict(corr=rc[1], alloc="top")))(make_bdfc(0.05, "bma", pool=True)),
    "KAL-pool": lambda: (lambda rc: (rc[0], dict(corr=rc[1])))(make_bdfc(0.05, "dl", pool=True, memory="kalman",
                                                                          q_over_s2=0.0)),
    "BMA-KAL-pool": lambda: (lambda rc: (rc[0], dict(corr=rc[1])))(make_bdfc(0.05, "bma", pool=True,
                                                                              memory="kalman", q_over_s2=0.0)),
}
avg = None
if "+avg" in arm:                                # <ARM>+avg<alpha>: evaluate the EMA-averaged server output
    arm, a_ = arm.split("+avg"); avg = float(a_)
if arm.startswith("BAW"):                       # BAW_<R>: BMA-pool DFC + bias-aware precision weights, horizon R
    rule, corr = make_bdfc(0.05, "bma", pool=True, weights="baw", Rh=float(arm.split("_")[1]))
    kw = dict(corr=corr)
elif arm.startswith("WGATE"):                     # WGATE_<t0>_<tau2c>: COVER alloc, BMA-pool, weights gated pi/RE
    _, t0, t2c = arm.split("_")
    rule, corr = make_bdfc(0.05, "bma", pool=True, wgate=(int(t0), float(t2c)))
    kw = dict(corr=corr)
elif arm.startswith("GATE"):                    # GATE_<t0>_<tau2c>
    _, t0, t2c = arm.split("_")
    rule, corr = make_bdfc(0.05, "bma", pool=True)
    kw = dict(corr=corr, alloc=make_gate(int(t0), float(t2c)))
else:
    rule, kw = ARMS[arm]()
if avg is not None:
    kw["avg"] = avg
    arm = f"{arm}+avg{avg}"
k, r, edge = tune(mk, rule, lr0=lr0, seed=WSEED + 1, **kw)
tag = f"{wn} h={h} hhet={hhet} lr0={lr0} D={D} S={S} t2s={t2s}" + (f" seed={WSEED}" if WSEED != 6000 else "")
print(f"{tag} | {arm} | {r['metric']:.6f} ± {r['se']:.6f} @ {k}{' EDGE' if edge else ''}", flush=True)
