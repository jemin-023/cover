"""Toy federated simulation: heterogeneous data size, compute, depth, availability, mid-round dropout.

Clients hold diagonal quadratics F_k(x) = 0.5 * sum_i h_ki (x_i - c_ki)^2 over two blocks
("bottom layers" and "top layers"). Weak clients 3, 4 train only the top block, so nobody can
learn their bottom-block preferences: the *attainable* target is argmin F_pi on the top block and
argmin of the pi-renormalised objective of clients {0,1,2} on the bottom block.
"""
import argparse
import numpy as np
from chorus import ChorusAggregator

K = 5
D_BLOCKS = [30, 30]
N_FRAC = np.array([0.50, 0.20, 0.15, 0.10, 0.05])     # data share (FedAvg weights)
TAU = np.array([40, 20, 10, 4, 2])                     # local steps per round (compute)
TRAINS = [[0, 1], [0, 1], [0, 1], [1], [1]]            # weak clients: top block only
AVAIL = np.array([1.0, 0.9, 0.8, 0.6, 0.5])
MIDDROP = np.array([0.0, 0.05, 0.1, 0.3, 0.3])
NOISE = np.array([0.5, 0.7, 1.0, 1.5, 2.0])            # per-step gradient noise std
PI = np.full(K, 1 / K)
METHODS = ["FedAvg-n", "FedAvg-unif", "FedNova-pi", "MIFA-pi",
           "CHORUS-perRound", "CHORUS-noMem", "CHORUS", "CHORUS-curv", "CHORUS-het"]
SCENARIOS = {
    "A": dict(desc="random availability + mid-round crashes", outage=None, depart=None),
    "B": dict(desc="A + client 4 offline rounds 150-250 (late outage)", outage=(150, 250), depart=None),
    "D": dict(desc="A + client 4 offline rounds 20-120 (early outage)", outage=(20, 120), depart=None),
    "C": dict(desc="A + client 1 leaves for good at round 100", outage=None, depart=(1, 100)),
    "E": dict(desc="A + weak unique client 4 leaves for good at round 20", outage=None, depart=(4, 20)),
}


def blocks():
    out, s = [], 0
    for d in D_BLOCKS:
        out.append(slice(s, s + d))
        s += d
    return out


def make_problem(seed, zeta=1.0):
    rng = np.random.default_rng(1000 + seed)
    D = sum(D_BLOCKS)
    h = rng.uniform(0.5, 2.0, size=(K, D))
    c = rng.normal(size=D) + zeta * rng.normal(size=(K, D))
    c[4, D_BLOCKS[0]:] += 1.5                          # client 4: unique "domain" in top block
    return h, c


def weighted_opt(h, c, wts):
    return (wts[:, None] * h * c).sum(0) / (wts[:, None] * h).sum(0)


def attainable_target(h, c, members):
    """Per block: pi-weighted optimum over member clients that train that block."""
    x = np.zeros(h.shape[1])
    for b, s in enumerate(blocks()):
        wts = np.array([PI[k] if (k in members and b in TRAINS[k]) else 0.0 for k in range(K)])
        x[s] = weighted_opt(h[:, s], c[:, s], wts)
    return x


def loss(h, c, x, k):
    return 0.5 * np.sum(h[k] * (x - c[k]) ** 2)


def schedule(seed, T, outage, depart):
    rng = np.random.default_rng(seed)
    present = rng.random((T, K)) < AVAIL
    if outage is not None:
        present[outage[0]:outage[1], 4] = False
    if depart is not None:
        present[depart[1]:, depart[0]] = False
    drop = rng.random((T, K)) < MIDDROP
    frac = rng.random((T, K))
    noise_seeds = rng.integers(0, 2**31, size=(T, K))
    return present, drop, frac, noise_seeds


def local_train(h, c, x, k, steps, lr, seed, curv=False, eps=1e-3):
    rng = np.random.default_rng(seed)
    bl = blocks()
    xl = x.copy()
    var_acc = np.zeros(len(bl))
    e0 = None
    for _ in range(steps):
        g_true = h[k] * (xl - c[k])
        na = np.sqrt(2) * NOISE[k] * rng.normal(size=xl.size)        # two half-batch grads
        nb = np.sqrt(2) * NOISE[k] * rng.normal(size=xl.size)
        ga, gb = g_true + na, g_true + nb
        g = 0.5 * (ga + gb)
        if e0 is None:
            e0 = 0.5 * (na + nb)                                     # the "first minibatch"
        for b in TRAINS[k]:
            var_acc[b] += np.sum((ga[bl[b]] - gb[bl[b]]) ** 2) / (4 * D_BLOCKS[b])
            xl[bl[b]] -= lr * g[bl[b]]
    g0 = h[k] * (x - c[k]) + e0                                      # secant on the same minibatch
    g1 = h[k] * (xl - c[k]) + e0
    if curv:                                                         # Hutchinson diag, same minibatch
        z = rng.choice([-1.0, 1.0], size=x.size)
        hz = ((h[k] * (x + eps * z - c[k]) + e0) - (h[k] * (x - eps * z - c[k]) + e0)) / (2 * eps)
        hhat = z * hz
    rep = {}
    for b in TRAINS[k]:
        s = bl[b]
        dx = xl[s] - x[s]
        q = np.sum((g1[s] - g0[s]) ** 2) / max(dx @ dx, 1e-300)
        rep[b] = ((x[s] - xl[s]) / (lr * steps), var_acc[b] / steps / steps, q)
        if curv:
            res = (g1[s] - g0[s]) - hhat[s] * dx
            rep[b] = rep[b] + (hhat[s], float(res @ res / max(dx @ dx, 1e-300)))
    return xl - x, rep


def run(method, seed, T, outage, depart, lr0=0.02, decay=50.0):
    h, c = make_problem(seed)
    bl = blocks()
    x = np.zeros(sum(D_BLOCKS))
    present, drop, frac, nseeds = schedule(seed, T, outage, depart)
    tau_eff = float(PI @ TAU)
    agg = None
    if method.startswith("CHORUS"):
        agg = ChorusAggregator(D_BLOCKS, PI, use_memory=(method != "CHORUS-noMem"),
                               optimizer_aware=(method != "CHORUS-perRound"),
                               hetero_tau=("het" in method))
    mem = [[None] * len(bl) for _ in range(K)]
    traj, f4 = [], []
    for t in range(T):
        lr = lr0 / (1 + t / decay)
        raw, reps = {}, {}
        for k in range(K):
            if not present[t, k]:
                continue
            steps = TAU[k]
            if drop[t, k]:
                steps = int(frac[t, k] * TAU[k])            # crashed after `steps` steps
                if steps == 0 or method in ("FedAvg-n", "FedAvg-unif"):
                    continue                                 # classic FedAvg discards stragglers
            d, rep = local_train(h, c, x, k, steps, lr, nseeds[t, k], curv=(method == "CHORUS-curv"))
            raw[k], reps[k] = d, rep
        x_old = x.copy()
        if method in ("FedAvg-n", "FedAvg-unif"):
            wts = N_FRAC if method == "FedAvg-n" else PI
            for b, s in enumerate(bl):
                ks = [k for k in raw if b in TRAINS[k]]
                if ks:
                    ws = np.array([wts[k] for k in ks])
                    x[s] += (ws[:, None] * np.stack([raw[k][s] for k in ks])).sum(0) / ws.sum()
        elif method in ("FedNova-pi", "MIFA-pi"):
            for k, rep in reps.items():
                for b, (y, *_) in rep.items():
                    mem[k][b] = y
            for b, s in enumerate(bl):
                if method == "FedNova-pi":
                    ks = [k for k in reps if b in reps[k]]
                    ys = [reps[k][b][0] for k in ks]
                else:
                    ks = [k for k in range(K) if mem[k][b] is not None]
                    ys = [mem[k][b] for k in ks]
                if ks:
                    ws = PI[ks]
                    x[s] -= lr * tau_eff * (ws[:, None] * np.stack(ys)).sum(0) / ws.sum()
        else:
            g, _ = agg.aggregate(reps, [x[s] for s in bl], eta_eff=lr * tau_eff)
            for b, s in enumerate(bl):
                x[s] -= lr * tau_eff * g[b]
        traj.append(x.copy())
        f4.append(loss(h, c, x, 4))
    return np.array(traj), np.array(f4), h, c


def fitted_weights(h, c, x, ks):
    """Which pi-like weights over clients `ks` is x stationary for? (least squares, sum w = 1)"""
    G = (h[ks] * (x[None, :] - c[ks])).T
    A = np.vstack([G, 1e3 * np.ones((1, len(ks)))])
    rhs = np.concatenate([np.zeros(G.shape[0]), [1e3]])
    w, *_ = np.linalg.lstsq(A, rhs, rcond=None)
    return w


def evaluate(scen, T, seeds):
    cfg = SCENARIOS[scen]
    members = [k for k in range(K) if not (cfg["depart"] and k == cfg["depart"][0])]
    print(f"\n=== Scenario {scen}: {cfg['desc']} (T={T}, seeds={seeds}) ===")
    hdr = f"{'method':16s} {'dist x*':>8s} {'@t=60':>7s} {'F_4 gap':>8s} {'shock':>7s} {'jitter':>7s}"
    if cfg["depart"]:
        hdr += f" {'dist x*_-dep':>12s}"
    print(hdr + "   fitted weights top block | bottom block")
    bl = blocks()
    for mth in METHODS:
        rows = {"d": [], "d60": [], "g4": [], "sh": [], "jit": [], "dm": [], "wt": [], "wb": []}
        for sd in range(seeds):
            traj, f4, h, c = run(mth, sd, T, cfg["outage"], cfg["depart"])
            xs = attainable_target(h, c, list(range(K)))
            tail = traj[-T // 10:]
            xbar = tail.mean(0)
            rows["d"].append(np.linalg.norm(xbar - xs))
            rows["d60"].append(np.linalg.norm(traj[60] - xs))
            rows["g4"].append(loss(h, c, xbar, 4) - loss(h, c, xs, 4))
            rows["jit"].append(np.mean([np.linalg.norm(z - xbar) for z in tail]))
            if cfg["outage"]:
                o0, o1 = cfg["outage"]
                rows["sh"].append(f4[o0:o1].max() - f4[o0 - 10:o0].mean())
            if cfg["depart"]:
                rows["dm"].append(np.linalg.norm(xbar - attainable_target(h, c, members)))
            rows["wt"].append(fitted_weights(h[:, bl[1]], c[:, bl[1]], xbar[bl[1]], list(range(K))))
            rows["wb"].append(fitted_weights(h[:, bl[0]], c[:, bl[0]], xbar[bl[0]], [0, 1, 2]))
        sh = f"{np.mean(rows['sh']):7.2f}" if rows["sh"] else f"{'-':>7s}"
        line = (f"{mth:16s} {np.mean(rows['d']):8.3f} {np.mean(rows['d60']):7.3f} "
                f"{np.mean(rows['g4']):8.3f} {sh} {np.mean(rows['jit']):7.3f}")
        if cfg["depart"]:
            line += f" {np.mean(rows['dm']):12.3f}"
        wt, wb = np.mean(rows["wt"], 0), np.mean(rows["wb"], 0)
        print(line + "   [" + ", ".join(f"{w:.2f}" for w in wt) + "] | ["
              + ", ".join(f"{w:.2f}" for w in wb) + "]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--T", type=int, default=400)
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--scenarios", default="ABDC")
    args = ap.parse_args()
    for s in args.scenarios:
        evaluate(s, args.T, args.seeds)


if __name__ == "__main__":
    main()
