"""check_lm8.py - regression check of the LM8 server safeguards in dc_arms (-tr<c>, -wu<R>, 2026-11-27).
(1) bitwise identity of existing arms: COVER-clip, FedNova-clip and EBDFC-k0.4-dq-tz-cap2-shat-clip run with the edited
    dc_arms vs the pre-edit dc_arms (path given as argv[1], e.g. `git show 13450b5:code/lm/dc_arms.py`), shared sketch A,
    world X, seed 100 (tuning seed), plus a new-vs-new control; theta_rel must be 0 (control 0 too).
(2) code path: COVER-tr1000-clip (a cap that never binds) must equal COVER-clip bitwise (the safeguard path's
    arithmetic with f = 1 is the heavy-ball update's).
(3) smoke: the safeguard arms finite at T_equiv, with their (t, eta_t, |u|, cap, f) trace.
usage: python code/lm/check_lm8.py <old dc_arms.py path> [T_equiv]   -> code/results/lm/lm8dev/check_lm8.jsonl"""
import os
import sys
import json
import importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fedlora as FL                                   # noqa: E402
import fedlora_dc as FDC                               # noqa: E402
import dc_arms as DCnew                                # noqa: E402

spec = importlib.util.spec_from_file_location("dc_old", sys.argv[1])
DCold = importlib.util.module_from_spec(spec)
spec.loader.exec_module(DCold)
Te = int(sys.argv[2]) if len(sys.argv) > 2 else 5
os.makedirs(os.path.join(FL.RES, "lm8dev"), exist_ok=True)
out = open(os.path.join(FL.RES, "lm8dev", "check_lm8.jsonl"), "a")
FDC.check_frozen()
pools = FL.load_pools()
fed = FL.Fed()
w, sd, hp = "X", 100, (1.0, 0.5)
ok_all = True


def emit(r):
    out.write(json.dumps(r) + "\n")
    out.flush()
    print(json.dumps(r), flush=True)


def run(mod, arm):
    FDC.DC = mod
    r = FDC.run_ref(fed, pools, w, arm, sd, hp, Te, FL.CFG["lr0"], FL.CFG["decay"], keep_theta=True)[0]
    FDC.DC = DCnew
    return r.pop("_theta"), r


_, restore = FDC.fix_sketch(fed, FL.make_world(pools, FDC.setup_world(w)[0], sd)[0], sd)
for arm in ("COVER-clip", "FedNova-clip", "EBDFC-k0.4-dq-tz-cap2-shat-clip"):
    (tn, rn), (to, ro), (tn2, rn2) = run(DCnew, arm), run(DCold, arm), run(DCnew, arm)
    d, c = FDC.theta_rel(tn, to), FDC.theta_rel(tn, tn2)
    ok = d == 0.0 and c == 0.0 and rn["xent"] == ro["xent"]
    ok_all &= ok
    emit(dict(check="bitwise", arm=arm, world=w, seed=sd, T=Te, theta_new_vs_old=d, theta_ctrl=c,
              xent=[rn["xent"], ro["xent"], rn2["xent"]], ok=ok))
tc, rc = run(DCnew, "COVER-clip")
tt, rt = run(DCnew, "COVER-tr1000-clip")
d = FDC.theta_rel(tc, tt)
ok = d == 0.0 and all(f == 1.0 for *_, f in rt["sg"])
ok_all &= ok
emit(dict(check="sg-path", arm="COVER-tr1000-clip vs COVER-clip", T=Te, theta_rel=d, ok=ok))
for arm in sys.argv[3:] or ("COVER-tr2-clip", "COVER-wu5-clip"):
    _, r = run(DCnew, arm)
    ok = bool(np.isfinite(r["xent"]))
    ok_all &= ok
    emit(dict(check="smoke", arm=arm, T=Te, xent=r["xent"], sg=r["sg"], ok=ok))
restore()
emit(dict(check="all", ok=bool(ok_all)))
