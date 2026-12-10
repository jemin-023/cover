"""lm12_c5.py - LM12-C5: GPT-2 with N = 20 clients of which 5 are sampled per round (addendum to prereg_lm12.md).
Edits NO frozen file; imports the frozen modules and patches their module globals in memory (only inside `apply_c5()`).

World "X20" = world X with every tier replicated 4 times:
  client j has tier j % 5 (tau = [40,20,10,4,2][tier], lowest layer, availability, mid-round drop as the 5-client world), own domain DOMAINS[tier];
  train blocks = N_TRAIN[tier] / 4 = [500,200,150,100,50] per client, disjoint, drawn from the own-domain pool (rho = 1, as world X; the totals per domain equal world X's);
  test = 50 distinct own-domain test blocks per client (20 x 50 = 1000 test blocks, as 5 x 200 in world X: same evaluation cost).
Sampling: every round exactly 5 of the 20 clients are sampled uniformly without replacement (rng [seed, 4], independent of the frozen streams); a sampled client then
still faces its tier's availability and mid-round drop (a sampled client can be absent). Weights: PI = 1/20 (FedNova-uniform among reporters), FedAvg-n N_FRAC among reporters.
A round with no reporter does no server step (patch of dc_arms.server_round; same arithmetic as the frozen function whenever at least one client reports).
usage: python code/lm/lm12_c5.py selftest | run --tag T --arms A --hps e,b [--lr0 x] --seeds S.. [--node n]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np                      # noqa: E402
import fedlora as FL                    # noqa: E402
import dc_arms as DC                    # noqa: E402
import fedlora_dc as FD                 # noqa: E402
import lm12_run as R12                  # noqa: E402

REP, NS, K5 = 4, 5, 5
N20 = REP * K5
STATE = dict(seed=None)
_ORIG = dict(make_world=FL.make_world, setup_world=FD.setup_world, apply_depart=FD.apply_depart, server_round=DC.server_round)


def n_train20():
    return np.tile(np.array([2000, 800, 600, 400, 200]) // REP, REP)


def make_world20(pools, rho, seed):
    assert rho == 1.0 and FL.K == N20
    rng = np.random.default_rng([seed, 1])
    perm = {d: rng.permutation(len(pools[d][0])) for d in FL.DOMAINS}
    ptr = dict.fromkeys(FL.DOMAINS, 0)
    train, test = [], []
    tpick = {}
    for j in range(N20):
        d = FL.DOMAINS[j % K5]
        n = int(FL.N_TRAIN[j])
        i = perm[d][ptr[d]: ptr[d] + n]
        ptr[d] += n
        assert len(i) == n, f"domain {d} pool exhausted"
        train.append(pools[d][0][i])
    for d in FL.DOMAINS:                                  # 4 clients per domain share 200 distinct test blocks, 50 each
        tpick[d] = rng.choice(len(pools[d][1]), 200, replace=False)
    for j in range(N20):
        d = FL.DOMAINS[j % K5]
        r = j // K5
        test.append(pools[d][1][tpick[d][50 * r: 50 * (r + 1)]])
    return train, test


def setup_world20(world):
    if world != "X20":
        return _ORIG["setup_world"](world)
    FL.N_TRAIN = n_train20()
    FL.N_FRAC = FL.N_TRAIN / FL.N_TRAIN.sum()
    return 1.0, None


def sample_mask(seed, T, n=N20, k=NS):
    rng = np.random.default_rng([seed, 4])
    m = np.zeros((T, n), bool)
    for t in range(T):
        m[t, rng.choice(n, k, replace=False)] = True
    return m


def apply_depart20(present, depart, T):
    present = _ORIG["apply_depart"](present, depart, T)
    present &= sample_mask(STATE["seed"], T)
    return present


def server_round20(arm, st, theta, buf, reps, *a, **kw):
    if not reps:
        return None
    return _ORIG["server_round"](arm, st, theta, buf, reps, *a, **kw)


def apply_c5():
    R12.apply_arm_patch()
    FL.K = DC.K = FD.K = N20
    FL.TAU, FL.AVAIL, FL.MIDDROP = np.tile(FL.TAU, REP), np.tile(FL.AVAIL, REP), np.tile(FL.MIDDROP, REP)
    FL.LOWEST = list(FL.LOWEST) * REP
    FL.PI = DC.PI = FD.PI = np.full(N20, 1 / N20)
    FL.N_TRAIN = n_train20()
    FL.N_FRAC = FL.N_TRAIN / FL.N_TRAIN.sum()
    FL.make_world = make_world20
    FD.setup_world = setup_world20
    FD.apply_depart = apply_depart20
    DC.server_round = server_round20


def selftest():
    """CPU checks of the world, the sampler and the patched constants (no model)."""
    pools = {d: (np.repeat(np.arange(3000)[:, None] + 100000 * i, 4, 1), np.repeat(np.arange(400)[:, None] + 100000 * i + 50000, 4, 1)) for i, d in enumerate(FL.DOMAINS)}
    apply_c5()
    assert FL.K == 20 and len(FL.TAU) == 20 and len(FL.LOWEST) == 20 and len(FL.AVAIL) == 20 and len(FL.MIDDROP) == 20 and len(FL.PI) == 20
    assert FL.TAU.tolist() == [40, 20, 10, 4, 2] * 4 and abs(float(FL.PI @ FL.TAU) - 15.2) < 1e-9
    rho, dep = FD.setup_world("X20")
    assert rho == 1.0 and dep is None and FL.N_TRAIN.tolist() == [500, 200, 150, 100, 50] * 4 and abs(FL.N_FRAC.sum() - 1) < 1e-12
    train, test = FL.make_world(pools, rho, 261)
    assert len(train) == 20 and len(test) == 20
    for j in range(20):
        assert len(train[j]) == FL.N_TRAIN[j] and len(test[j]) == 50
        dom = j % 5
        assert (train[j][:, 0] // 100000 == dom).all() and (test[j][:, 0] // 100000 == dom).all()
    for dom in range(5):                                                  # disjoint train blocks and distinct test blocks inside a domain
        tr = np.concatenate([train[j][:, 0] for j in range(20) if j % 5 == dom])
        te = np.concatenate([test[j][:, 0] for j in range(20) if j % 5 == dom])
        assert len(set(tr.tolist())) == len(tr) and len(set(te.tolist())) == len(te)
    tr2, _ = FL.make_world(pools, rho, 261)
    assert all((a == b).all() for a, b in zip(train, tr2)), "world is not deterministic in the seed"
    m = sample_mask(261, 40)
    assert (m.sum(1) == 5).all() and (m == sample_mask(261, 40)).all() and not (m == sample_mask(262, 40)).all()
    freq = sample_mask(1, 4000).mean(0)
    assert np.abs(freq - 0.25).max() < 0.03, freq
    STATE["seed"] = 261
    pres = FD.apply_depart(np.ones((40, 20), bool), None, 40)
    assert (pres == m).all()
    # tier of each sampled client: expected one per tier
    tiers = np.array([m[:, j::5].sum() for j in range(5)]) / 40
    # alloc is per tier through the tiled arrays
    U = np.zeros((40, 20))
    assert [FL.alloc("COVER-clip", k, 3, U)[0] for k in (0, 5, 10, 15)] == [40, 40, 40, 40]
    assert [FL.alloc("full-same-clip", k, 3, U) for k in (3, 8, 18)] == [(4, 0)] * 3
    assert FL.alloc("NoWeak-clip", 4, 3, U)[0] == 0 and FL.alloc("NoWeak-clip", 19, 3, U)[0] == 0
    # empty-round guard
    assert DC.server_round(DC.Arm("NoWeak-rtr2-r0-clip"), None, [], [], {}, {}, {}, 0.2, 0, (1.0, 0.5), 15.2) is None
    print("c5 selftest ok: 20 tiled clients, disjoint own-domain blocks, 5 sampled per round (freq 0.25 +- %.3f), tier-mean sampled per round %s, "
          "weights PI = 1/20, tau_eff 15.2, empty-round guard" % (np.abs(freq - 0.25).max(), np.round(tiers, 2).tolist()))


def run_main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--arms", nargs="+", required=True)
    ap.add_argument("--seeds", nargs="+", type=int, required=True)
    ap.add_argument("--hps", required=True)
    ap.add_argument("--lr0", type=float, default=FL.CFG["lr0"])
    ap.add_argument("--T", type=int, default=FL.CFG["T"])
    ap.add_argument("--node", default="")
    args = ap.parse_args(argv)
    FD.check_frozen()
    apply_c5()
    os.makedirs(FL.RES, exist_ok=True)
    pools = FL.load_pools()
    hp = tuple(float(x) for x in args.hps.split(","))
    out = open(os.path.join(FL.RES, f"{args.tag}_w{args.node}0.jsonl"), "a")
    done = set()
    for f in os.listdir(FL.RES):
        if f.startswith(args.tag + "_w") and f.endswith(".jsonl"):
            for line in open(os.path.join(FL.RES, f)):
                r = json.loads(line)
                done.add((r["arm"], r["seed"], round(r["lr0"], 6)))
    fed = FL.Fed()
    for a in args.arms:
        for sd in args.seeds:
            if (a, sd, round(args.lr0, 6)) in done:
                continue
            STATE["seed"] = sd
            rows = FD.run_ref(fed, pools, "X20", a, sd, hp, args.T, args.lr0, FL.CFG["decay"])
            for r in rows:
                r["n_clients"], r["k_sampled"] = N20, NS
                out.write(json.dumps(r) + "\n")
            out.flush()
            p, q = rows
            print(f"[c5 {args.node}] X20 {a} seed {sd} lr0 {args.lr0} hp {hp}: plain {p['xent']:.4f} PP2 {q['xent']:.4f} {p.get('secs', 0):.0f}s", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "selftest":
        selftest()
    elif sys.argv[1] == "run":
        run_main(sys.argv[2:])
    else:
        raise SystemExit("usage: lm12_c5.py selftest | run <args>")
