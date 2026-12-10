"""fedlora_regimes.py - failure-regime worlds for the GPT-2 dev probes G1 and G2 (research/2026-12-06_failure_regimes).

Imports fedlora.py (frozen, md5 checked by fedlora_dc), fedlora_dc.run_ref and dc_arms unchanged. Adds worlds only, by
wrapping fedlora.make_world for the duration of one run_ref call (every global is restored afterwards):
  Xf<p>  X (rho = 1), then the first floor(f n) train blocks of client 3 (legal) and of client 4 (code) move to clients 0-2,
         split 2000:800:600 by largest remainder (each domain separately), f = p/100. Test sets exactly as X.
         Weak-only share of legal and code = 1 - f. N_TRAIN / N_FRAC are set to the new sizes (FedAvg-n, mixt).
  Xp     X, but client k holds domain PERM_DOM[k]: strong devices 0-2 hold dialog/legal/code, weak devices 3-4 hold
         news/wiki. Devices (TAU, AVAIL, MIDDROP, step rule) and sizes 2000/800/600/400/200 stay with the client index.
Server steps are pinned to world X's picks for every new world (no retuning): SAFE2 = COVER-rtr2-r0-clip (1.0, 0.5),
FedNova-clip (0.3, 0.5) (lm2t X pick), FedAvg-n (1.0, 0.0) (untuned, as in LM9).

  .venv-lm/Scripts/python code/lm/fedlora_regimes.py check            (CPU data-level acceptance check, no model)
  .venv-lm/Scripts/python code/lm/fedlora_regimes.py check --run      (+ run-level bitwise check, Xf0 vs X, T = 5)
  .venv-lm/Scripts/python code/lm/fedlora_regimes.py run --plan g1 --seeds 170 171 172 --tag g1dev --node L
"""
import os
import sys
import json
import argparse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

HP = {"COVER-rtr2-r0-clip": (1.0, 0.5), "FedNova-clip": (0.3, 0.5), "FedAvg-n": (1.0, 0.0)}
PERM_DOM = ["dialog", "legal", "code", "news", "wiki"]
STRONG_W = np.array([2000, 800, 600])
PLANS = {   # job order: the most informative pairs first, so a partial output can already be read
    "g1": [("Xf25", ["COVER-rtr2-r0-clip", "FedNova-clip"]), ("Xf50", ["COVER-rtr2-r0-clip", "FedNova-clip"])],
    "g2": [("Xp", ["COVER-rtr2-r0-clip", "FedNova-clip", "FedAvg-n"])],
    # G1 follow-up (2026-12-07): FedNova-clip at its H pick (1.0, 0.5) on Xf50 / Xf25 (baseline-step check), and the
    # pure share-0.25 world Xf75 (share vs mixing). An arm entry is a name (step from HP) or (name, step).
    "g1b": [("Xf50", [("FedNova-clip", (1.0, 0.5))]),
            ("Xf75", ["COVER-rtr2-r0-clip", ("FedNova-clip", (1.0, 0.5))]),
            ("Xf25", [("FedNova-clip", (1.0, 0.5))])],
    # Baseline-step checks (2026-12-07 night): FedNova-clip at (1.0, 0.5) on Xp (G2 best step), and both FedNova-clip
    # steps on X itself (seeds 170-172; X is not a regime world, so run() passes it straight to run_ref). The X (0.3, 0.5)
    # rerun doubles as a device-drift probe against LM9's rows on the same seeds.
    "g2b": [("Xp", [("FedNova-clip", (1.0, 0.5))])],
    "x0": [("X", ["FedNova-clip", ("FedNova-clip", (1.0, 0.5))])],
}


def split_lr(m, w=STRONG_W):
    """m blocks over the strong clients in proportion w, largest remainder; sums to m exactly."""
    q = m * w / w.sum()
    c = np.floor(q).astype(int)
    c[np.argsort(-(q - c), kind="stable")[: m - c.sum()]] += 1
    assert c.sum() == m
    return c


def world_kind(world):
    if world.startswith("Xf"):
        return "Xf", int(world[2:]) / 100
    if world == "Xp":
        return "Xp", None
    return None, None


def build(FL, orig_make_world, pools, world, seed):
    """Returns (train, test, n_train) for a regime world; FL's N_TRAIN must be X's when this is called."""
    kind, f = world_kind(world)
    if kind == "Xp":
        dom = FL.DOMAINS
        FL.DOMAINS = list(PERM_DOM)
        try:
            train, test = orig_make_world(pools, 1.0, seed)
        finally:
            FL.DOMAINS = dom
        return train, test, FL.N_TRAIN.copy()
    train, test = orig_make_world(pools, 1.0, seed)
    train = [t.copy() for t in train]
    for src in (3, 4):
        m = int(np.floor(f * len(train[src])))
        moved, train[src] = train[src][:m], train[src][m:]
        c, p = split_lr(m), 0
        for j in range(3):
            train[j] = np.concatenate([train[j], moved[p: p + c[j]]])
            p += c[j]
    return train, test, np.array([len(t) for t in train], dtype=FL.N_TRAIN.dtype)


def install(FD):
    """Registers the regime worlds in fedlora_dc and wraps fedlora.make_world. Returns the run function."""
    FL = FD.FL
    orig = FL.make_world
    for p in (0, 25, 50, 75):
        FD.WSPEC[f"Xf{p}"] = dict(rho=1.0)
    FD.WSPEC["Xp"] = dict(rho=1.0)
    cur = {"world": None, "seed": None, "n": None}

    def make_world(pools, rho, seed):
        if cur["world"] is None:
            return orig(pools, rho, seed)
        assert rho == 1.0 and seed == cur["seed"], (rho, seed, cur)
        n_x = FL.N_TRAIN.copy()
        train, test, n = build(FL, orig, pools, cur["world"], seed)
        assert n.sum() == n_x.sum()
        cur["n"] = n
        FL.N_TRAIN = n                                   # setup_world already ran: FedAvg-n weights and mixt read these
        FL.N_FRAC = n / n.sum()
        return train, test

    FL.make_world = make_world

    def run(fed, pools, world, arm, seed, hp, T, lr0, decay, **kw):
        n0, f0 = FL.N_TRAIN.copy(), FL.N_FRAC.copy()
        cur["world"], cur["seed"] = (world, seed) if world_kind(world)[0] else (None, None)
        cur["n"] = None
        try:
            rows = FD.run_ref(fed, pools, world, arm, seed, hp, T, lr0, decay, **kw)
        finally:
            cur["world"] = cur["seed"] = None
            FL.N_TRAIN, FL.N_FRAC = n0, f0
        n = cur["n"] if cur["n"] is not None else FL.N_TRAIN
        for r in rows:
            r["n_train"] = [int(x) for x in n]
            if world == "Xp":
                r["domains"] = list(PERM_DOM)
        return rows

    return run, orig


# ================================================================ acceptance check
def check_data(FL, orig, pools, seeds):
    """Data-level: Xf0 == X bitwise; block conservation; moved rows are legal / code; Xp clients single-domain."""
    out = []
    idx = {}
    for d in FL.DOMAINS:
        for row in pools[d][0]:
            idx.setdefault(row.tobytes(), set()).add(d)
    dom_of = lambda row: idx[row.tobytes()]
    for sd in seeds:
        FL.N_TRAIN = np.array([2000, 800, 600, 400, 200])
        trX, teX = orig(pools, 1.0, sd)
        tr0, te0, n0 = build(FL, orig, pools, "Xf0", sd)
        ok0 = all(np.array_equal(a, b) for a, b in zip(trX, tr0)) and all(np.array_equal(a, b) for a, b in zip(teX, te0))
        ok0 = ok0 and list(n0) == [2000, 800, 600, 400, 200]
        rec = dict(seed=sd, xf0_equal_x=bool(ok0))
        for p in (25, 50, 75):
            f = p / 100
            tr, te, n = build(FL, orig, pools, f"Xf{p}", sd)
            all_x = np.concatenate(trX)
            all_f = np.concatenate(tr)
            same_multiset = sorted(r.tobytes() for r in all_x) == sorted(r.tobytes() for r in all_f)
            test_same = all(np.array_equal(a, b) for a, b in zip(teX, te))
            extra = [dom_of(r) for j in range(3) for r in tr[j][len(trX[j]):]]
            moved_ok = all(e <= {"legal", "code"} for e in extra)
            m3, m4 = int(np.floor(f * 400)), int(np.floor(f * 200))
            weak_share_legal = 1 - m3 / 400
            rec[f"Xf{p}"] = dict(n=[int(x) for x in n], conserved=bool(same_multiset), test_same=bool(test_same),
                                 moved_only_legal_code=bool(moved_ok), moved=[m3, m4],
                                 weak_only_share=weak_share_legal, ok=bool(same_multiset and test_same and moved_ok
                                                                           and n.sum() == 4000))
        trp, tep, np_ = build(FL, orig, pools, "Xp", sd)
        single = [set().union(*[dom_of(r) for r in trp[k]]) == {PERM_DOM[k]} for k in range(5)]
        test_dom = []
        for k in range(5):
            tset = {r.tobytes() for r in pools[PERM_DOM[k]][1]}
            test_dom.append(all(r.tobytes() in tset for r in tep[k]))
        rec["Xp"] = dict(n=[len(t) for t in trp], train_single_domain=single, test_own_domain=test_dom,
                         ok=bool(all(single) and all(test_dom) and [len(t) for t in trp] == [2000, 800, 600, 400, 200]))
        rec["ok"] = bool(ok0 and all(rec[f"Xf{p}"]["ok"] for p in (25, 50, 75)) and rec["Xp"]["ok"])
        out.append(rec)
        print(json.dumps(rec), flush=True)
    return out


def check_run(FD, run, pools, seed, T=5):
    """Run-level: Xf0 through the wrapper vs run_ref on X, same replayed sketch A; every row number and final theta."""
    FL = FD.FL
    fed = FL.Fed()
    out = []
    for a in ["COVER-rtr2-r0-clip", "FedNova-clip"]:
        _, restore = FD.fix_sketch(fed, FL.make_world(pools, 1.0, seed)[0], seed)
        r1 = FD.run_ref(fed, pools, "X", a, seed, HP[a], T, FL.CFG["lr0"], FL.CFG["decay"], keep_theta=True)
        r2 = run(fed, pools, "Xf0", a, seed, HP[a], T, FL.CFG["lr0"], FL.CFG["decay"], keep_theta=True)
        restore()
        th1, th2 = r1[0].pop("_theta"), r2[0].pop("_theta")
        th_eq = all(np.array_equal(x, y) for l1, l2 in zip(th1, th2) for x, y in zip(l1, l2))
        keys = ["xent", "worst", "weak", "mixt", "acc", "worst_acc", "jitter", "pc", "pacc", "steps", "base_pc"]
        rows_eq = all(r1[i].get(k) == r2[i].get(k) for i in range(2) for k in keys)
        rec = dict(arm=a, seed=seed, T=T, theta_bitwise=bool(th_eq), rows_equal=bool(rows_eq),
                   xent_x=r1[0]["xent"], xent_xf0=r2[0]["xent"], ok=bool(th_eq and rows_eq))
        out.append(rec)
        print(json.dumps(rec), flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "run"])
    ap.add_argument("--run", action="store_true", help="check: also the run-level bitwise check (GPU)")
    ap.add_argument("--plan", nargs="+", default=["g1"], choices=list(PLANS))
    ap.add_argument("--seeds", nargs="+", type=int, default=[170, 171, 172])
    ap.add_argument("--tag", default="g1dev")
    ap.add_argument("--node", default="L")
    args = ap.parse_args()

    import fedlora_dc as FD                           # noqa: E402  (imports torch; md5-checks fedlora.py)
    FD.check_frozen()
    FL = FD.FL
    run, orig = install(FD)
    pools = FL.load_pools()
    os.makedirs(FL.RES, exist_ok=True)

    if args.cmd == "check":
        recs = check_data(FL, orig, pools, args.seeds)
        if args.run:
            recs += check_run(FD, run, pools, args.seeds[0])
        allok = all(r["ok"] for r in recs)
        with open(os.path.join(FL.RES, "check_regimes.jsonl"), "a") as f:
            for r in recs:
                f.write(json.dumps(r) + "\n")
            f.write(json.dumps(dict(check="all", ok=bool(allok), run_level=args.run)) + "\n")
        print("ALL OK" if allok else "CHECK FAILED", flush=True)
        sys.exit(0 if allok else 1)

    jobs = []
    for plan in args.plan:
        for sd in args.seeds:                         # seed-major: each seed's pairs finish together
            for w, arms in PLANS[plan]:
                for a in arms:
                    a, hp = (a, HP[a]) if isinstance(a, str) else a
                    jobs.append((w, a, sd, tuple(hp)))
    done = FL.done_keys(args.tag)
    jobs = [j for j in jobs if FL.key(j) not in done]
    out = open(os.path.join(FL.RES, f"{args.tag}_w{args.node}0.jsonl"), "a")
    fed = FL.Fed()
    for (w, a, sd, hp) in jobs:
        rows = run(fed, pools, w, a, sd, hp, FL.CFG["T"], FL.CFG["lr0"], FL.CFG["decay"])
        for r in rows:
            out.write(json.dumps(r) + "\n")
        out.flush()
        p, q = rows
        print(f"{w} {a} seed {sd} hp {hp}: plain {p['xent']:.4f} PP2 {q['xent']:.4f}  {p.get('secs', 0):.0f}s",
              flush=True)


if __name__ == "__main__":
    main()
