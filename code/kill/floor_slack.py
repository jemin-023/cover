"""WP3b: the coverage floor in loss units (Prop 7.6 of 02_math/07), measured at the end of training.

For the tuned top-only FedNova arm and the deep arm, rerun training (same seeds, same tuned server optimizer), keep the
final adapter parameters S, and on the clients' full training sets (uniform pi) compute:
  gap      = |grad_low F_pi(S)|^2              (lower-block stationarity gap; Prop 7.6: Pi_out^2 |grad_low F_Out|^2 at a
                                                top-only fixed point, 0 at a covered fixed point)
  slack    = F_pi(S) - F_pi(S with only the lower blocks re-optimised by full-batch GD, 300 steps, backtracking)
  resid    = |Pi_N grad_low F_N(S)| / |grad_low F_pi(S)|   (distance from the mean-field identity; 0 at a fixed point)
  cos      = cos(grad_low F_pi, grad_low F_Out)            (the identity predicts +1 at a top-only fixed point)
and the realised test gain G = F_pi,test(top-only) - F_pi,test(deep) from the same runs.
  python kill/floor_slack.py deep    # 6-layer net, the 8 WP3 worlds, seeds 20-24, hps from results/wp3_deepnet.json
  python kill/floor_slack.py small   # 3-layer net, worlds S2 REV O L S1, seeds 20-24, hps from results/confirm_c2.json
"""
import os
import sys
import json
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np

MODE = sys.argv[1] if len(sys.argv) > 1 else "deep"
if MODE == "deep":
    import deepnet as dn  # noqa: F401  (monkeypatches smallnet / harness for the 6-layer worlds)
    WORLDS, HP_FILE, ARMS2 = dn.WORLD_NAMES, "wp3_deepnet.json", ("FedNova", "FedNova+deep")
else:
    import k12_arms  # noqa: F401  (registers FedNova+deep)
    WORLDS, HP_FILE, ARMS2 = ["S2", "REV", "O", "L", "S1"], "confirm_c2.json", ("FedNova", "FedNova+deep")
import smallnet as sm
import harness as h
SEEDS = range(20, 25)
RES = os.path.join(os.path.dirname(__file__), "..", "results")


def final_params(world, arm, seed, hp, T=200):
    outage, depart = h.setup(world)
    spec = h.ARMS[arm][1]()
    sm.PI = h.pis()[spec["pi"]]
    ref = {}

    def nova(t, reps, raw, present, lr, tau_eff, S):       # FedNova-pi; keeps a reference to e6b's parameter list
        ref["S"] = S
        out = []
        for l in range(sm.L):
            P = [k for k in reps if l in reps[k]]
            out.append(None if not P else
                       -lr * tau_eff * sum(sm.PI[k] * reps[k][l][0] for k in P) / sum(sm.PI[k] for k in P))
        return out
    plain = hp[0] == "mom" and hp[1] == 1.0 and hp[2] == 0.0
    hist, _ = sm.e6b("plugin", seed, T, outage, depart, server_lr=None if plain else hp[1],
                     server_mom=None if (plain or hp[0] != "mom") else hp[2], plugin=nova, alloc=spec.get("alloc"))
    return [s.copy() for s in ref["S"]], float(np.mean([np.mean(x[2]) for x in hist[-4:]]))   # = harness "xent"


def measures(world, seed, S):
    h.setup(world)
    sm.PI = np.full(sm.K, 1 / sm.K)
    W0, train, _, _ = sm.make_world(seed)
    U, V = sm.core_bases(W0, train, None)
    core = sm.Core(W0, U, V)
    low = [l for l in range(sm.L) if l < max(sm.LOWEST)]
    weak = [k for k in range(sm.K) if sm.LOWEST[k] > 0]
    strong = [k for k in range(sm.K) if sm.LOWEST[k] == 0]

    def per_client(Sx):
        out = []
        for k in range(sm.K):
            loss, g = sm.loss_grads(core.weights(Sx), *train[k])
            out.append((loss, [core.grad(g[l], l) for l in low]))
        return out

    def F_and_g(Sx):
        pc = per_client(Sx)
        return np.mean([p[0] for p in pc]), [np.mean([p[1][i] for p in pc], 0) for i in range(len(low))], pc
    F0, g, pc = F_and_g(S)
    gap = float(sum(np.sum(x ** 2) for x in g))
    gN = [np.mean([pc[k][1][i] for k in strong], 0) for i in range(len(low))]
    gO = [np.mean([pc[k][1][i] for k in weak], 0) for i in range(len(low))]
    PiN = len(strong) / sm.K
    resid = np.sqrt(sum(np.sum((PiN * x) ** 2) for x in gN)) / max(np.sqrt(gap), 1e-300)
    cos = float(sum(np.sum(a * b) for a, b in zip(g, gO)) /
                max(np.sqrt(gap * sum(np.sum(b ** 2) for b in gO)), 1e-300))
    Sx, F, step = [s.copy() for s in S], F0, 1.0
    for _ in range(300):                                   # re-optimise the lower blocks only (backtracking GD)
        while True:
            Sy = [s.copy() for s in Sx]
            for i, l in enumerate(low):
                Sy[l] = Sx[l] - step * g[i]
            Fy, gy, _ = F_and_g(Sy)
            if Fy <= F - 0.5 * step * sum(np.sum(x ** 2) for x in g) or step < 1e-6:
                break
            step *= 0.5
        Sx, F, g = Sy, Fy, gy
        step = min(step * 2, 4.0)
    return dict(F_train=F0, gap=gap, slack=F0 - F, resid=float(resid), cos=cos)


def job(a):
    world, arm, seed, hp = a
    S, Ftest = final_params(world, arm, seed, hp)
    m = measures(world, seed, S)
    m["F_test"] = Ftest
    return a[:3], m


if __name__ == "__main__":
    from multiprocessing import Pool
    best = json.load(open(os.path.join(RES, HP_FILE)))["best"]
    jobs = [(w, a, sd, tuple(best[f"{w}|{a}"])) for w in WORLDS for a in ARMS2 for sd in SEEDS]
    with Pool(os.cpu_count()) as pool:
        res = dict(pool.imap_unordered(job, jobs))
    out = {f"{w}|{a}|{sd}": m for (w, a, sd), m in res.items()}
    json.dump(out, open(os.path.join(RES, f"floor_slack_{MODE}.json"), "w"))
    print(f"{'world':11s} {'arm':13s} {'gap':>10s} {'slack':>9s} {'resid':>6s} {'cos':>6s} {'F_test':>7s}   "
          "(means over seeds 20-24)")
    rows = []
    for w in WORLDS:
        for a in ARMS2:
            ms = [res[(w, a, sd)] for sd in SEEDS]
            print(f"{w:11s} {a:13s} {np.mean([m['gap'] for m in ms]):10.3e} {np.mean([m['slack'] for m in ms]):9.4f} "
                  f"{np.mean([m['resid'] for m in ms]):6.2f} {np.mean([m['cos'] for m in ms]):6.2f} "
                  f"{np.mean([m['F_test'] for m in ms]):7.4f}")
        G = np.mean([res[(w, ARMS2[0], sd)]["F_test"] - res[(w, ARMS2[1], sd)]["F_test"] for sd in SEEDS])
        dS = np.mean([res[(w, ARMS2[0], sd)]["slack"] - res[(w, ARMS2[1], sd)]["slack"] for sd in SEEDS])
        more = sum(res[(w, ARMS2[0], sd)]["slack"] > res[(w, ARMS2[1], sd)]["slack"] for sd in SEEDS)
        rows.append((w, G, dS, more))
    print("\nworld        realised gain G   slack(top) - slack(deep)   seeds with slack(top) > slack(deep)")
    for w, G, dS, more in rows:
        print(f"{w:11s} {G:+.4f}           {dS:+.4f}                    {more}/5")
    Gs, dSs = np.array([r[1] for r in rows]), np.array([r[2] for r in rows])
    rk = lambda x: np.argsort(np.argsort(x))
    print(f"\nSpearman(slack difference, realised gain) = {np.corrcoef(rk(dSs), rk(Gs))[0, 1]:.2f}; "
          f"Pearson = {np.corrcoef(dSs, Gs)[0, 1]:.2f}")
