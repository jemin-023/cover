"""fedlora_dropout.py - forced-dropout scenarios on GPT-2 (research/2026-12-09_dropout). Built like fedlora_regimes.py:
fedlora.py, fedlora_dc.py and dc_arms.py are imported unchanged (md5 checked by fedlora_dc.check_frozen and the kernel).

World X (rho = 1, client k = domain k) with a forced absence applied to the presence mask AFTER the usual availability /
crash draw, so every random stream stays paired with the no-event run of the same seed. Rounds are 0-based, T = 40.
  X       no event (paired reference, rerun on the same hardware)
  X~S8    clients 0-2 (every strong device) absent rounds 15-22: weak-only stretch
  X~D0    client 0 (strongest device, most data) leaves for good at round 15
  X~DM    clients 0-2 leave for good at round 15: only the two weak devices remain
  X~RJ    client 0 absent rounds 15-24, rejoins at round 25
  X~CH    high-churn fleet: availability 0.5 and mid-round crash rate 0.3 for every client, the whole run
  X~S3    clients 0-2 absent rounds 15-17 (short outage; toy: tie)
  X~D4    client 4 leaves for good at 15 (= fedlora_dc world L)
Mechanism (all reversible, restored after every run): fedlora_dc.WSPEC gets the scenario worlds (rho 1.0 and
depart=("scen", name)); fedlora_dc.apply_depart is wrapped (old (k, frac) tuples still go to the original); X~CH swaps
fedlora.AVAIL / MIDDROP for the run.
Extras on every row (no effect on the trajectory, checked bitwise by `check`):
  trace  per-round per-client test CE on a fixed subset (first N_TRACE test blocks of each client), after the server step
  nrep   per-round number of reporters
Dev candidate arm "SAFE2~pm" (research/2026-12-09_dropout, toy p_fix.py): SAFE2 with each block's clipped reports scaled
by the pi-mass of that block's reporters (|ks| / K with uniform pi), so the server step shrinks when devices are missing
and is unchanged with full participation. Implemented by wrapping fedlora.clip_reports for that arm only (the round-0
reference of -r0 is computed from the scaled reports). Rows carry arm "COVER-rtr2-r0-clip~pm".
COVER+PW arm "SAFE2~pw" (research/d2/2026-12-11_dropout/COVER_PW.md, Lean D2PartialWork): a client cut short by a
mid-round crash (a_k < tau_k steps done) reports raw / (lr * tau_k) instead of raw / (lr * a_k), i.e. its FedNova report
times a_k / tau_k (tau_k = the steps fedlora.alloc planned for it this round). Implemented by recording alloc's planned
steps (wrapping fedlora.alloc) and wrapping fed.local for that arm only; a complete report is returned untouched
(bitwise SAFE2 without crashes, checked by `check --run`). Rows carry arm "COVER-rtr2-r0-clip~pw".

  .venv-lm/Scripts/python code/lm/fedlora_dropout.py check            (CPU mask check)
  .venv-lm/Scripts/python code/lm/fedlora_dropout.py check --run      (+ GPU: X~none == X bitwise with trace on, T = 5;
                                                                      ~pm == SAFE2 bitwise under full participation)
  .venv-lm/Scripts/python code/lm/fedlora_dropout.py run --plan dr1 --seeds 600 601 --tag dr1 --node k0
"""
import os
import sys
import json
import time
import argparse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

SAFE2 = "COVER-rtr2-r0-clip"
PM = SAFE2 + "~pm"
PW = SAFE2 + "~pw"
HP = {SAFE2: (1.0, 0.5), PM: (1.0, 0.5), PW: (1.0, 0.5), "FedNova-clip": (0.3, 0.5), "FedAvg-n": (1.0, 0.0)}
T_REF = 40
N_TRACE = 48
# scenario -> list of (first round, last round inclusive, clients) at T = 40; fractions of T for other T
SCEN = {"X~none": [], "X~S3": [(15, 17, [0, 1, 2])], "X~S8": [(15, 22, [0, 1, 2])], "X~D0": [(15, 39, [0])],
        "X~D4": [(15, 39, [4])], "X~DM": [(15, 39, [0, 1, 2])], "X~RJ": [(15, 24, [0])], "X~CH": []}
CHURN = {"X~CH": (np.full(5, 0.5), np.full(5, 0.3))}
ARMS = [SAFE2, "FedNova-clip", "FedAvg-n", PM]
PLANS = {   # seed-major job order (run() loops seeds outside); most informative scenarios first
    "dr1": ["X", "X~CH", "X~DM", "X~S8", "X~D0", "X~RJ"],
    "pw": ["X~CH", "X"],      # COVER+PW GPT-2 test (research/d2/2026-12-11_dropout/prereg_pw_gpt2.md)
}


def scen_mask(name, T):
    m = np.zeros((T, 5), bool)
    for a, b, cl in SCEN[name]:
        a2, b2 = int(round(a * T / T_REF)), int(round((b + 1) * T / T_REF))
        m[a2:b2, cl] = True
    return m


def install(FD):
    FL, DC = FD.FL, FD.DC
    for name in SCEN:
        FD.WSPEC[name] = dict(rho=1.0, depart=("scen", name))
    orig_depart = FD.apply_depart

    def apply_depart(present, depart, T):
        if depart is not None and depart[0] == "scen":
            return present & ~scen_mask(depart[1], T)
        return orig_depart(present, depart, T)

    FD.apply_depart = apply_depart
    orig_mw, orig_sr, orig_clip, orig_alloc = FL.make_world, DC.server_round, FL.clip_reports, FL.alloc
    cur = {"test": None, "trace": None, "nrep": None, "fed": None, "pm": False, "planned": None, "npw": 0}

    def alloc(arm, k, t, U):                          # record the planned steps (used by ~pw only; result unchanged)
        out = orig_alloc(arm, k, t, U)
        cur["planned"] = out[0]
        return out

    FL.alloc = alloc

    def make_world(pools, rho, seed):
        tr, te = orig_mw(pools, rho, seed)
        cur["test"] = [t[:N_TRACE] for t in te]
        return tr, te

    def server_round(arm, st, theta, buf, reps, *a, **kw):
        out = orig_sr(arm, st, theta, buf, reps, *a, **kw)
        if cur["trace"] is not None:
            ce, _ = cur["fed"].evaluate(theta, cur["test"])
            cur["trace"].append([round(float(c), 5) for c in ce])
            cur["nrep"].append(len(reps))
        return out

    def clip_reports(ys):
        out = orig_clip(ys)
        if cur["pm"]:
            m = len(ys) / FL.K
            out = [[v * m for v in y] for y in out]
        return out

    FL.make_world, DC.server_round, FL.clip_reports = make_world, server_round, clip_reports

    def run(fed, pools, world, arm, seed, hp, T, lr0, decay, trace=True, **kw):
        a0, m0 = FL.AVAIL.copy(), FL.MIDDROP.copy()
        if world in CHURN:
            FL.AVAIL, FL.MIDDROP = CHURN[world]
        cur["fed"], cur["pm"], cur["npw"] = fed, arm == PM, 0
        cur["trace"], cur["nrep"] = ([], []) if trace else (None, None)
        if arm == PW:                                 # COVER+PW: cut-short report x (done / planned) steps
            orig_local = fed.local

            def local_pw(theta, data, steps, lowest, lr, rng, ckpt=False):
                rep, raw = orig_local(theta, data, steps, lowest, lr, rng, ckpt)
                if steps < cur["planned"]:
                    f = steps / cur["planned"]
                    rep = {l: [v * f for v in vs] for l, vs in rep.items()}
                    cur["npw"] += 1
                return rep, raw
            fed.local = local_pw
        try:
            rows = FD.run_ref(fed, pools, world, SAFE2 if arm in (PM, PW) else arm, seed, hp, T, lr0, decay, **kw)
        finally:
            FL.AVAIL, FL.MIDDROP = a0, m0
            cur["pm"] = False
            fed.__dict__.pop("local", None)
        for r in rows:
            if arm in (PM, PW):
                r["arm"] = r["arm"].replace(SAFE2, arm)
            if arm == PW:
                r["n_pw"] = cur["npw"]
            r["scen"] = world
            if trace:
                r["trace"], r["nrep"] = cur["trace"], cur["nrep"]
        cur["trace"] = cur["nrep"] = None
        return rows

    return run


# ================================================================ acceptance checks
def check_masks():
    ok = True
    m = scen_mask("X~S8", 40)
    ok &= m[15:23, :3].all() and m.sum() == 24
    m = scen_mask("X~D0", 40)
    ok &= m[15:, 0].all() and m.sum() == 25
    m = scen_mask("X~RJ", 40)
    ok &= m[15:25, 0].all() and not m[25:].any() and m.sum() == 10
    ok &= not scen_mask("X~none", 40).any() and not scen_mask("X~CH", 40).any()
    m = scen_mask("X~DM", 40)
    ok &= m[15:, :3].all() and not m[:, 3:].any()
    rec = dict(check="masks", ok=bool(ok))
    print(json.dumps(rec), flush=True)
    return [rec]


def check_run(FD, run, pools, seed, T=5):
    """GPU, T = 5: (a) X~none with trace == X through run_ref without wrappers active (trace off), every row number and
    final theta bitwise; (b) ~pm == SAFE2 bitwise with all clients forced present (AVAIL = 1, MIDDROP = 0)."""
    FL = FD.FL
    fed = FL.Fed()
    out = []
    keys = ["xent", "worst", "weak", "mixt", "acc", "worst_acc", "jitter", "pc", "pacc", "steps", "base_pc"]
    for a in [SAFE2, "FedNova-clip", "FedAvg-n"]:
        _, restore = FD.fix_sketch(fed, FL.make_world(pools, 1.0, seed)[0], seed)
        r1 = run(fed, pools, "X", a, seed, HP[a], T, FL.CFG["lr0"], FL.CFG["decay"], trace=False, keep_theta=True)
        r2 = run(fed, pools, "X~none", a, seed, HP[a], T, FL.CFG["lr0"], FL.CFG["decay"], trace=True, keep_theta=True)
        restore()
        th1, th2 = r1[0].pop("_theta"), r2[0].pop("_theta")
        th_eq = all(np.array_equal(x, y) for l1, l2 in zip(th1, th2) for x, y in zip(l1, l2))
        rows_eq = all(r1[i].get(k) == r2[i].get(k) for i in range(2) for k in keys)
        rec = dict(check="trace_off_on", arm=a, seed=seed, T=T, theta_bitwise=bool(th_eq), rows_equal=bool(rows_eq),
                   trace_len=len(r2[0].get("trace", [])), ok=bool(th_eq and rows_eq and len(r2[0]["trace"]) == T))
        out.append(rec)
        print(json.dumps(rec), flush=True)
    a0, m0 = FL.AVAIL.copy(), FL.MIDDROP.copy()
    FL.AVAIL, FL.MIDDROP = np.ones(5), np.zeros(5)
    try:
        _, restore = FD.fix_sketch(fed, FL.make_world(pools, 1.0, seed)[0], seed)
        r1 = run(fed, pools, "X", SAFE2, seed, HP[SAFE2], T, FL.CFG["lr0"], FL.CFG["decay"], trace=False, keep_theta=True)
        r2 = run(fed, pools, "X", PM, seed, HP[PM], T, FL.CFG["lr0"], FL.CFG["decay"], trace=False, keep_theta=True)
        r3 = run(fed, pools, "X", PW, seed, HP[PW], T, FL.CFG["lr0"], FL.CFG["decay"], trace=False, keep_theta=True)
        restore()
    finally:
        FL.AVAIL, FL.MIDDROP = a0, m0
    th1, th2 = r1[0].pop("_theta"), r2[0].pop("_theta")
    th3 = r3[0].pop("_theta")
    th_eq3 = all(np.array_equal(x, y) for l1, l3 in zip(th1, th3) for x, y in zip(l1, l3))
    rec3 = dict(check="pw_full_participation", seed=seed, T=T, theta_bitwise=bool(th_eq3), n_pw=r3[0].get("n_pw"),
                xent=[r1[0]["xent"], r3[0]["xent"]], ok=bool(th_eq3 and r1[0]["xent"] == r3[0]["xent"] and r3[0]["n_pw"] == 0))
    out.append(rec3)
    print(json.dumps(rec3), flush=True)
    th_eq = all(np.array_equal(x, y) for l1, l2 in zip(th1, th2) for x, y in zip(l1, l2))
    rec = dict(check="pm_full_participation", seed=seed, T=T, theta_bitwise=bool(th_eq), xent=[r1[0]["xent"], r2[0]["xent"]],
               ok=bool(th_eq and r1[0]["xent"] == r2[0]["xent"]))
    out.append(rec)
    print(json.dumps(rec), flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "run"])
    ap.add_argument("--run", action="store_true", help="check: also the GPU run-level checks")
    ap.add_argument("--plan", nargs="+", default=["dr1"], choices=list(PLANS))
    ap.add_argument("--arms", nargs="+", default=ARMS, choices=ARMS + [PW])
    ap.add_argument("--seeds", nargs="+", type=int, default=[600])
    ap.add_argument("--check_seed", type=int, default=100)
    ap.add_argument("--T", type=int, default=T_REF)
    ap.add_argument("--tag", default="dr1")
    ap.add_argument("--node", default="L")
    args = ap.parse_args()

    if args.cmd == "check" and not args.run:
        recs = check_masks()
        print("ALL OK" if all(r["ok"] for r in recs) else "CHECK FAILED", flush=True)
        sys.exit(0 if all(r["ok"] for r in recs) else 1)

    import fedlora_dc as FD                           # noqa: E402  (imports torch; md5-checks fedlora.py)
    FD.check_frozen()
    FL = FD.FL
    run = install(FD)
    pools = FL.load_pools()
    os.makedirs(FL.RES, exist_ok=True)

    if args.cmd == "check":
        recs = check_masks() + check_run(FD, run, pools, args.check_seed)
        allok = all(r["ok"] for r in recs)
        with open(os.path.join(FL.RES, "check_dropout.jsonl"), "a") as f:
            for r in recs:
                f.write(json.dumps(r) + "\n")
            f.write(json.dumps(dict(check="all", ok=bool(allok))) + "\n")
        print("ALL OK" if allok else "CHECK FAILED", flush=True)
        sys.exit(0 if allok else 1)

    path = os.path.join(FL.RES, f"{args.tag}_w{args.node}.jsonl")
    done = set()
    if os.path.exists(path):
        for line in open(path):
            r = json.loads(line)
            done.add((r["world"], r["arm"], r["seed"]))
    jobs = [(w, a, sd) for sd in args.seeds for plan in args.plan for w in PLANS[plan] for a in args.arms
            if (w, a, sd) not in done]
    print(f"{len(jobs)} jobs", flush=True)
    fed = FL.Fed()
    cur_seed, restore = None, None
    with open(path, "a") as out:
        for (w, a, sd) in jobs:
            if sd != cur_seed:                        # one sketch A per seed, replayed in every scenario and arm (pairing)
                if restore is not None:
                    restore()
                _, restore = FD.fix_sketch(fed, FL.make_world(pools, 1.0, sd)[0], sd)
                cur_seed = sd
            t0 = time.time()
            rows = run(fed, pools, w, a, sd, HP[a], args.T, FL.CFG["lr0"], FL.CFG["decay"])
            for r in rows:
                r["secs_job"] = round(time.time() - t0, 1)
                out.write(json.dumps(r) + "\n")
            out.flush()
            os.fsync(out.fileno())                    # power-cut safe: the run's rows are on disk before the next run
            p, q = rows
            print(f"{w} {a} seed {sd}: plain {p['xent']:.4f} PP2 {q['xent']:.4f}  {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
