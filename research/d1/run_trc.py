"""D1 GPT-2 smoke runner: COVER-rtr2-r0-clip (SAFE2, LM9) with and without the temporal reference clip (TRC).

Nothing in code/lm is edited: fedlora_dc.run_ref is used as is. An arm name ending in "~trc" (or "~trcinf" for the
kappa = inf mechanism-off control) builds the base dc_arms.Arm and, inside DC.server_round, swaps FL.clip_reports for a
stateful per-layer TRC clip (layers are visited in increasing order over the layers that have reporters, exactly as in
server_round). TRC (research/d1/D1_TRC.md): cap_l = min(kappa med_l, kappa ref_l), ref_l = median(last 5 stored_l + [med_l]),
stored_l = min(med_l, kappa ref_l); kappa = FL.CLIP_KAPPA = 2. No history -> plain in-round clip.

  tools/memguard.sh .venv-lm/bin/python research/d1/run_trc.py --world X --seeds 175 170 --arms COVER-rtr2-r0-clip \
      COVER-rtr2-r0-clip~trc --T 40 --out research/d1/smoke_trc.jsonl
"""
import os, sys, json, argparse, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
LM = os.path.join(HERE, "..", "..", "code", "lm")
sys.path.insert(0, LM)
import fedlora as FL            # noqa: E402
import dc_arms as DC            # noqa: E402
import fedlora_dc as FD         # noqa: E402

_Arm, _server_round, _clip = DC.Arm, DC.server_round, FL.clip_reports


def make_arm(name):
    base, _, suf = name.partition("~")
    a = _Arm(base)
    a.trc = suf in ("trc", "trcinf")
    a.trc_kappa = float("inf") if suf == "trcinf" else FL.CLIP_KAPPA
    a.trc_hist = {}
    a.trc_diag = []                                   # per round: number of layers where TRC cut harder than in-round
    return a


def trc_server_round(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=None):
    if not getattr(arm, "trc", False):
        return _server_round(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=raws)
    layers = [l for l in range(FL.L) if any(l in reps[k] for k in reps)]
    it = iter(layers)
    bind = [0]

    def clip(ys):
        l = next(it)
        kap = arm.trc_kappa
        norms = [float(sum((v.float() ** 2).sum() for v in y)) ** 0.5 for y in ys]
        med = float(np.median(norms))
        cap = FL.CLIP_KAPPA * med
        h = arm.trc_hist.setdefault(l, [])
        if np.isfinite(kap) and h:
            ref = float(np.median(h[-5:] + [med]))
            if kap * ref < cap and max(norms) > kap * ref:
                bind[0] += 1
            cap = min(cap, kap * ref)
            h.append(min(med, kap * ref))
        elif np.isfinite(kap):
            h.append(med)
        return [[v * min(1.0, cap / max(n, 1e-30)) for v in y] for y, n in zip(ys, norms)]

    FL.clip_reports = clip
    try:
        r = _server_round(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=raws)
    finally:
        FL.clip_reports = _clip
    arm.trc_diag.append((t, len(reps), bind[0]))
    return r


DC.Arm = make_arm
DC.server_round = trc_server_round

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--world", default="X")
    ap.add_argument("--seeds", nargs="+", type=int, required=True)
    ap.add_argument("--arms", nargs="+", required=True)
    ap.add_argument("--T", type=int, default=40)
    ap.add_argument("--hp", default="1.0,0.5")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    FD.check_frozen()
    hp = tuple(float(x) for x in a.hp.split(","))
    pools = FL.load_pools()
    fed = FL.Fed()
    out = open(a.out, "a")
    for sd in a.seeds:
        for arm in a.arms:
            holder = {}
            orig = DC.Arm

            def grab(name, _o=orig):
                x = _o(name); holder["a"] = x; return x
            DC.Arm = grab
            rows = FD.run_ref(fed, pools, a.world, arm, sd, hp, a.T, FL.CFG["lr0"], FL.CFG["decay"])
            DC.Arm = orig
            ar = holder.get("a")
            if ar is not None and getattr(ar, "trc", False):
                rows[0]["trc"] = ar.trc_diag
            for r in rows:
                r["d1_runner"] = "research/d1/run_trc.py"
                out.write(json.dumps(r) + "\n")
            out.flush()
            nb = sum(x[2] for x in ar.trc_diag) if ar is not None and getattr(ar, "trc", False) else None
            print(f"{a.world} seed {sd} {arm}: plain {rows[0]['xent']:.4f} PP2 {rows[1]['xent']:.4f} "
                  f"worst {rows[0]['worst']:.3f} trc_binds {nb} {rows[0].get('secs', 0):.0f}s", flush=True)
