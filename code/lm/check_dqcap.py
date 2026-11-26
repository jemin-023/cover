"""check_dqcap.py - Task 1 check of the direction-#2 DQ defence port (dc_arms -cap<c> / -shat, 2026-11-27).
(1) bitwise identity: an existing arm (EBDFC-k0.4-dq-tz-clip) run with the edited dc_arms vs the pre-edit dc_arms (git
    revision given as argv[1]) on a shared sketch A, plus a ref-vs-ref control; (2) smoke: world Q, seed 100, T=6,
    EBDFC-k0.4-dq-tz-clip vs EBDFC-k0.4-dq-tz-cap2-shat-clip, honest and under the nslie:0 attack: finite, wmax <= 2.
usage: python code/lm/check_dqcap.py <old dc_arms.py path> [T_equiv]"""
import os, sys, json, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fedlora as FL
import fedlora_dc as FDC
import dc_arms as DCnew

spec = importlib.util.spec_from_file_location("dc_old", sys.argv[1])
DCold = importlib.util.module_from_spec(spec); spec.loader.exec_module(DCold)
Te = int(sys.argv[2]) if len(sys.argv) > 2 else 5
out = open(os.path.join(FL.RES, "dq2", "check_dqcap.jsonl"), "a")
pools = FL.load_pools()
fed = FL.Fed()
w, sd, hp = "Q", 100, (1.0, 0.5)


def emit(r):
    out.write(json.dumps(r) + "\n"); out.flush(); print(json.dumps(r), flush=True)


_, restore = FDC.fix_sketch(fed, FL.make_world(pools, FDC.setup_world(w)[0], sd)[0], sd)
ths = {}
for lab, mod in (("new", DCnew), ("old", DCold), ("new2", DCnew)):
    FDC.DC = mod
    r = FDC.run_ref(fed, pools, w, "EBDFC-k0.4-dq-tz-clip", sd, hp, Te, FL.CFG["lr0"], FL.CFG["decay"], keep_theta=True)[0]
    ths[lab] = (r.pop("_theta"), r["xent"])
FDC.DC = DCnew
restore()
emit(dict(check="bitwise", arm="EBDFC-k0.4-dq-tz-clip", world=w, seed=sd, T=Te,
          theta_new_vs_old=FDC.theta_rel(ths["new"][0], ths["old"][0]), theta_ctrl=FDC.theta_rel(ths["new"][0], ths["new2"][0]),
          xent=[ths[k][1] for k in ("new", "old", "new2")]))
for att in (None, "nslie:0"):
    for arm in ("EBDFC-k0.4-dq-tz-clip", "EBDFC-k0.4-dq-tz-cap2-shat-clip"):
        p, q = FDC.run_ref(fed, pools, w, arm, sd, hp, 6, FL.CFG["lr0"], FL.CFG["decay"], attack=att)
        dc = p.get("dc", {})
        emit(dict(check="smoke", world=w, seed=sd, T=6, arm=arm, attack=att, plain=p["xent"], pp2=q["xent"],
                  finite=bool(np.isfinite(p["xent"]) and np.isfinite(q["xent"])), wmax=dc.get("wmax"), secs=p.get("secs")))
