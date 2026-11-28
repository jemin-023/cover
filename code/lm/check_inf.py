"""check_inf.py - acceptance checks of fedlora_inf.py (prereg_lm10.md, "Implementation" item 2). Must pass on the GPU
kernel before any seed 190+ runs. Uses USED seeds only (100).
  (a) bitwise neutrality: fedlora_inf rows == fedlora_dc.run_ref rows (xent, pc, hist, PP2) for (Q, COVER-rtr2-r0-clip),
      (QX, FedAvg-n), (QX, FedNova-clip), seed 100, T = 10, same sketch A (fedlora_dc.fix_sketch)
  (b) shares sum to 1 within 1e-6 in every round (rows of (a))
  (c) with hp (1, 0): theta_{t+1} - theta_t = -lr tau_eff Delta_l (FedNova-clip, COVER-clip), = Delta_l (FedAvg-n), layer
      by layer, 3 rounds, relative error <= 1e-5
  (d) --exclude 0: client 0 absent in every round; clients 1-4 keep the presence / crash / frac draws (recomputed from
      default_rng(seed)) and the per-client step counts of the full run; FL.AVAIL restored
  (e) synthetic hand case (2 layers, 3 reporters, one clipped report, one top-only reporter) vs hand-computed shares
Writes code/results/lm/check_inf.jsonl (one row per check, last row {"check": "all", "ok": ..., "scope": ...}).
  python code/lm/check_inf.py            full (GPU)
  python code/lm/check_inf.py --cpu      only the model-free checks (d: RNG part, e), scope "cpu"; not an acceptance
"""
import os
import sys
import json
import argparse
import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fedlora as FL                                   # noqa: E402
import dc_arms as DC                                   # noqa: E402
import fedlora_dc as FD                                # noqa: E402
import fedlora_inf as FI                               # noqa: E402

K = FL.K
SEED = 100
ROWS = []
CFG = dict(T=10, ev=5, evc=1)          # (a) rounds / eval cadence, (c) eval cadence; --small shortens them (CPU box)


def rec(check, ok, **kw):
    r = dict(check=check, ok=bool(ok), **kw)
    ROWS.append(r)
    print(json.dumps(r), flush=True)
    return ok


# ---------------------------------------------------------------- (e) hand case (no model)
def hand_case():
    t = lambda *v: [torch.tensor([float(x)], dtype=torch.float64) for x in v]                    # a "report": 3 one-element tensors
    # layer 0 reported by clients 0, 1; layer 1 by clients 0, 1, 2 (client 2 is top-only)
    reps = {0: {0: t(1, 0, 0), 1: t(.6, .8, 0)},
            1: {0: t(0, 2, 0), 1: t(0, .6, .8)},
            2: {1: t(6, 0, 8)}}                                              # norm 10 vs median(1,1,10) = 1: capped to 2
    pi = np.array([.4, .3, .3, 0., 0.])
    nf = np.array([.6, .2, .2, 0., 0.])
    out = {}
    # COVER-clip (kappa = 2). layer 1: cap = 2 -> c_2 = 0.2. Layer 0 has no clipping (norms 1, 2: cap 2 x 1.5 = 3).
    # w layer 0 = (4/7, 3/7); layer 1 = (.4, .3, .3). Hand values (exact fractions, see WORKLOG LM10 entry):
    #   C_0 = (4/7,0,0) | (.24,.32,0)   C_1 = (0,6/7,0) | (0,.18,.24)   C_2 = - | (.36,0,.48)
    #   Delta = (4/7,6/7,0) | (.6,.5,.72), |Delta|^2 = 52/49 + 1.1284 = 2.1896245
    #   s = (0.2879628974, 0.4555547685, 0.2564823341), |Delta| = 1.4797379801
    i = FI.influence(DC.Arm("COVER-clip"), reps, {}, pi=pi, n_frac=nf, kappa=2.0)
    out["cover"] = i
    ok = (np.allclose([i["s"][0], i["s"][1], i["s"][2]], [0.2879628974, 0.4555547685, 0.2564823341], atol=1e-9)
          and i["s"][3] is None and i["s"][4] is None and abs(i["dnorm"] - 1.4797379801) < 1e-9 and i["n_rep"] == 3
          and np.allclose(i["c"][:3], [1.0, 1.0, 0.2]) and np.allclose(i["w"][:3], [(4 / 7 + .4) / 2, (3 / 7 + .3) / 2, .3])
          and abs(sum(s for s in i["s"] if s is not None) - 1) < 1e-12)
    rec("e_hand_cover_clip", ok, s=i["s"], c=i["c"], w=i["w"], dnorm=i["dnorm"])
    # FedAvg-n on the same reports used as raw deltas: weights n/n(R_l) = (.75,.25) | (.6,.2,.2), c = 1 (never clipped).
    # hand values: s = (0.2106448678, 0.0900398288, 0.6993153035), |Delta| = 2.5891504398
    i = FI.influence(DC.Arm("FedAvg-n"), {}, reps, pi=pi, n_frac=nf, kappa=2.0)
    out["naive"] = i
    ok = (np.allclose([i["s"][0], i["s"][1], i["s"][2]], [0.2106448678, 0.0900398288, 0.6993153035], atol=1e-9)
          and abs(i["dnorm"] - 2.5891504398) < 1e-9 and i["c"][:3] == [1.0, 1.0, 1.0]
          and np.allclose(i["w"][:3], [(.75 + .6) / 2, (.25 + .2) / 2, .2]))
    rec("e_hand_fedavg_n", ok, s=i["s"], c=i["c"], w=i["w"], dnorm=i["dnorm"])
    # clip = False non-naive arm (FedNova): same weights as COVER-clip, c = 1
    i = FI.influence(DC.Arm("FedNova"), reps, {}, pi=pi, n_frac=nf, kappa=2.0)
    rec("e_hand_unclipped", i["c"][:3] == [1.0, 1.0, 1.0] and abs(sum(s for s in i["s"] if s is not None) - 1) < 1e-12)


# ---------------------------------------------------------------- (d) RNG part (no model)
def rng_part(seeds=(100, 101, 102), T=40):
    ok, detail = True, []
    for sd in seeds:
        full, excl = {}, {}
        for tag, av in (("full", np.array(FL.AVAIL, float)), ("excl", np.where(np.arange(K) == 0, 0.0, FL.AVAIL))):
            srng = np.random.default_rng(sd)
            present = srng.random((T, K)) < av
            drop, frac = srng.random((T, K)) < FL.MIDDROP, srng.random((T, K))
            U = np.random.default_rng([sd, 3]).random((T, K))
            (full if tag == "full" else excl).update(present=present, drop=drop, frac=frac, U=U)
        same = all(np.array_equal(full[k][:, 1:], excl[k][:, 1:]) for k in ("present", "drop", "frac", "U"))
        same &= np.array_equal(full["drop"][:, 0], excl["drop"][:, 0]) and np.array_equal(full["frac"][:, 0], excl["frac"][:, 0])
        c0 = not excl["present"][:, 0].any() and full["present"][:, 0].all()
        ok &= bool(same and c0)
        detail.append(dict(seed=sd, cols_1_4_equal=bool(same), client0_never_present=bool(c0)))
    rec("d_exclusion_rng_draws", ok, detail=detail)


# ---------------------------------------------------------------- model checks
def same_row(a, b):
    return (a["xent"] == b["xent"] and a["pc"] == b["pc"] and a["hist"] == b["hist"] and a.get("steps") == b.get("steps")
            and a.get("pacc") == b.get("pacc"))


def check_a_b(fed, pools):
    ok_a = ok_b = True
    for world, arm, hp in (("Q", "COVER-rtr2-r0-clip", (1.0, 0.5)), ("QX", "FedAvg-n", (1.0, 0.0)),
                           ("QX", "FedNova-clip", (0.3, 0.5))):
        _, restore = FD.fix_sketch(fed, FL.make_world(pools, FD.setup_world(world)[0], SEED)[0], SEED)
        try:
            u1 = FD.run_ref(fed, pools, world, arm, SEED, hp, CFG["T"], 0.2, 20.0, eval_every=CFG["ev"])
            w = FI.run_inf(fed, pools, world, arm, SEED, hp, CFG["T"], 0.2, 20.0, eval_every=CFG["ev"])
            eq = same_row(u1[0], w[0]) and same_row(u1[1], w[1])
            ctrl = None
            if not eq:                              # control: is the unwrapped path itself reproducible?
                u2 = FD.run_ref(fed, pools, world, arm, SEED, hp, CFG["T"], 0.2, 20.0, eval_every=CFG["ev"])
                ctrl = same_row(u1[0], u2[0])
        finally:
            restore()
        dnorm_ok = all(isinstance(e["dnorm"], float) for e in w[0]["inf"])
        rec(f"a_bitwise_{world}_{arm}", eq and len(w[0]["inf"]) == CFG["T"] and len(w[1]["inf"]) == CFG["T"],
            xent_unwrapped=u1[0]["xent"], xent_wrapped=w[0]["xent"], xent_pp2_unwrapped=u1[1]["xent"],
            xent_pp2_wrapped=w[1]["xent"], rounds_logged=len(w[0]["inf"]), unwrapped_reproducible=ctrl)
        ok_a &= eq
        errs = []
        for e in w[0]["inf"]:
            if e["n_rep"] > 0 and e["dnorm"] > 0:
                errs.append(abs(sum(s for s in e["s"] if s is not None) - 1))
        ok_ = len(errs) == CFG["T"] and max(errs) <= 1e-6 and dnorm_ok
        rec(f"b_shares_sum_{world}_{arm}", ok_, max_abs_err=max(errs) if errs else None, rounds=len(errs),
            mean_s=[float(np.mean([e["s"][k] for e in w[0]["inf"] if e["s"][k] is not None] or [np.nan])) for k in range(K)])
        ok_b &= ok_
    return ok_a, ok_b


def check_c(fed, pools):
    ok = True
    for arm in ("FedNova-clip", "COVER-clip", "FedAvg-n"):
        world, hp, T = "QX", (1.0, 0.0), 3
        tau_eff = float(FL.PI @ FL.TAU)
        errs, cmin, layers_seen = [], 1.0, 0

        def probe(t, info, before, after, lr, te, a, reps, raws):
            nonlocal cmin, layers_seen
            for l in range(FL.L):
                diff = torch.cat([(after[l][j] - before[l][j]).reshape(-1) for j in range(3)])
                if l in info["delta_l"]:
                    exp = info["delta_l"][l] * (1.0 if a.naive else -lr * te)
                    errs.append(float((diff - exp).norm() / exp.norm().clamp_min(1e-300)))
                    layers_seen += 1
                else:
                    errs.append(float(diff.norm()))             # a layer nobody reported must not move
            if info["c"] and any(c is not None for c in info["c"]):
                cmin = min(cmin, min(c for c in info["c"] if c is not None))
        _, restore = FD.fix_sketch(fed, FL.make_world(pools, FD.setup_world(world)[0], SEED)[0], SEED)
        try:
            FI.run_inf(fed, pools, world, arm, SEED, hp, T, 0.2, 20.0, exclude=None, probe=probe, eval_every=CFG["evc"])
        finally:
            restore()
        ok_ = bool(errs) and max(errs) <= 1e-5
        rec(f"c_delta_matches_update_{arm}", ok_, max_rel_err=max(errs) if errs else None, layer_updates_checked=layers_seen,
            rounds=T, min_clip_factor_seen=cmin, tau_eff=tau_eff)
        ok &= ok_
    return ok


def check_d(fed, pools):
    world, arm, hp, T = "QX", "FedNova-clip", (1.0, 0.5), 6
    _, restore = FD.fix_sketch(fed, FL.make_world(pools, FD.setup_world(world)[0], SEED)[0], SEED)
    avail0 = FL.AVAIL
    vals0 = np.array(FL.AVAIL, float).copy()
    try:
        full = FI.run_inf(fed, pools, world, arm, SEED, hp, T, 0.2, 20.0, eval_every=3)
        ex = FI.run_inf(fed, pools, world, arm, SEED, hp, T, 0.2, 20.0, exclude=0, eval_every=3)
    finally:
        restore()
    sf, se = full[0]["steps"], ex[0]["steps"]
    restored = FL.AVAIL is avail0 and np.array_equal(np.array(FL.AVAIL, float), vals0)
    s0_none = all(e["s"][0] is None for e in ex[0]["inf"]) and len(ex[0]["inf"]) == T
    ok = (se[0] == 0 and sf[0] > 0 and sf[1:] == se[1:] and restored and s0_none and ex[0]["exclude"] == 0
          and full[0]["exclude"] is None)
    rec("d_exclusion_run", ok, steps_full=sf, steps_excluded=se, avail_restored=bool(restored), s0_always_null=s0_none)
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cpu", action="store_true")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--small", action="store_true", help="(a) T=3, evals only at the end (CPU box); same checks")
    ap.add_argument("--out", default=os.path.join(FL.RES, "check_inf.jsonl"))
    args = ap.parse_args()
    hand_case()
    rng_part()
    scope = "cpu"
    if not args.cpu:
        scope = "full" if args.device == "cuda" else "full-" + args.device + ("-small" if args.small else "")
        FD.check_frozen()
        pools = FL.load_pools()
        if args.small:
            CFG.update(T=3, ev=3, evc=3)
        fed = FL.Fed(dev=args.device, amp=args.device == "cuda", compile_model=False) if args.device != "cuda" else FL.Fed()
        check_a_b(fed, pools)
        check_c(fed, pools)
        check_d(fed, pools)
    ok = all(r["ok"] for r in ROWS)
    rec("all", ok, scope=scope, n_checks=len(ROWS), device=args.device, T_a=CFG["T"])
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w") as f:
        for r in ROWS:
            f.write(json.dumps(r) + "\n")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
