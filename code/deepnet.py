"""WP3: does the coverage floor matter on a deeper net? A dose-response test with depth-localised heterogeneity.

Net: 6-layer numpy MLP 16-48-48-48-48-48-8 (10.4k weights), FFA-LoRA adapters (A = gradient-SVD basis, B trained, r = 8).
World: a random teacher T. Client k's teacher = T + common shift (size 0.5, all layers, shared by everyone) + its own
rank-2 shift of size dose_low * sigma_k in layers 0-3 and dose_top * sigma_k in layers 4-5 (sigma = 1, 1, 1, 1, 2.29:
client 4 is the unique domain, as in smallnet). Each teacher's logits are centred by its own mean (balanced classes).
The pretrained student starts at T and is fine-tuned on the base task for 2000 steps (it has no biases, so it must absorb
the logit centring); its layers stay within 12-48 % of T's, so a shift in teacher layer l acts mainly on student layer l.
Compute, availability and crashes as in smallnet; weak clients 3, 4 train the top two layers. A full-depth step costs
24.0k vs 12.0k MAC/sample for a top-two step (ratio 2.005), so deep = s//2 full-depth steps.

Worlds are named "W<dose_low>_<dose_top>"; "W0_0" is IID apart from the shared shift, "W0_0.4" differs only on top.
  python deepnet.py run      # FedNova vs FedNova+deep, momentum grid tuned on 100-102, 10 paired seeds 20-29
  python deepnet.py tau      # per-block heterogeneity tau_b^2 at the start and at the end of tuned top-only training
"""
import os
import sys
import json
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import smallnet as sm
import harness as h

sm.DIMS = [16, 48, 48, 48, 48, 48, 8]
sm.L = len(sm.DIMS) - 1
sm.ADAPTER = "ffa"
LOW_LAYERS = range(0, 4)
TOP_LOWEST = 4
SIGMA = np.array([1.0, 1.0, 1.0, 1.0, 0.8 / 0.35])
h.D0["LOWEST"] = [0, 0, 0, TOP_LOWEST, TOP_LOWEST]
DOSE = [0.0, 0.15]
COMMON = 0.5
PRETRAIN = 2000
WORLD_NAMES = ["W0_0", "W0_0.15", "W0_0.4", "W0.1_0.15", "W0.2_0.15", "W0.3_0.15", "W0.45_0.15", "W0.6_0.15"]
SEEDS = range(20, 30)


def make_world_deep(seed):
    rng = np.random.default_rng(seed)
    L, D = sm.L, sm.DIMS
    T = [sm.he(rng, D[l + 1], D[l]) for l in range(L)]

    def lowrank(l, scale, r=2):
        P = rng.normal(size=(D[l + 1], r)) @ rng.normal(size=(r, D[l]))
        return scale * P * np.linalg.norm(T[l]) / np.linalg.norm(P)

    common = [lowrank(l, COMMON) for l in range(L)]
    own = [[lowrank(l, 1.0) for l in range(L)] for _ in range(sm.K)]       # drawn whatever the dose: paired worlds
    dose = [DOSE[0] if l in LOW_LAYERS else DOSE[1] for l in range(L)]
    teachers = [[T[l] + common[l] + dose[l] * SIGMA[k] * own[k][l] for l in range(L)] for k in range(sm.K)]
    Xref = rng.normal(size=(20000, D[0]))

    def sample(teacher, n):                       # each teacher's logits centred by its own mean: balanced classes
        X = rng.normal(size=(n, D[0]))
        off = -sm.forward(teacher, Xref)[0][-1].mean(0)
        return X, (sm.forward(teacher, X)[0][-1] + off).argmax(1)

    Xb, yb = sample(T, 20000)
    train = [sample(teachers[k], sm.N_TRAIN[k]) for k in range(sm.K)]
    test = [sample(teachers[k], 2000) for k in range(sm.K)]
    W0 = [w.copy() for w in T]
    for s in range(PRETRAIN):
        idx = rng.integers(0, len(yb), 128)
        _, g = sm.loss_grads(W0, Xb[idx], yb[idx])
        W0 = [W0[l] - 0.05 * g[l] for l in range(L)]
    return W0, train, test, rng


sm.make_world = make_world_deep
_orig_setup = h.setup


def setup(world):
    out = _orig_setup("S2")
    lo, top = world[1:].split("_")
    DOSE[0], DOSE[1] = float(lo), float(top)
    return out


h.setup = setup


def deep(t, k, steps):
    return (max(1, steps // 2), 0) if sm.LOWEST[k] > 0 else (steps, None)


h.ARMS["FedNova"] = (h.MOM_GRID, lambda: dict(method="FedNova-pi", pi="unif"))
h.ARMS["FedNova+deep"] = (h.MOM_GRID, lambda: dict(method="FedNova-pi", pi="unif", alloc=deep))


def block_tau2(core, S, train):
    """Between-client heterogeneity of full-batch adapter gradients at S, per block (uniform pi)."""
    g = [[core.grad(gr, l).ravel() for l, gr in enumerate(sm.loss_grads(core.weights(S), *train[k])[1])]
         for k in range(sm.K)]
    out = []
    for l in range(sm.L):
        G = np.stack([g[k][l] for k in range(sm.K)])
        out.append(float(np.mean(np.sum((G - G.mean(0)) ** 2, 1)) / G.shape[1]))
    return out


def tau_job(a):
    """tau_b^2 at the start point and at the end of top-only FedNova with its tuned server optimizer."""
    world, seed, hp = a
    setup(world)
    sm.PI = np.full(sm.K, 1 / sm.K)
    W0, train, _, _ = make_world_deep(seed)
    U, V = sm.core_bases(W0, train, None)
    core = sm.Core(W0, U, V)
    S0 = [np.zeros((U[l].shape[1], V[l].shape[1])) for l in range(sm.L)]
    last = {}

    def nova(t, reps, raw, present, lr, tau_eff, S):           # FedNova-pi, recording the parameters it sees
        last["S"] = [s.copy() for s in S]
        out = []
        for l in range(sm.L):
            P = [k for k in reps if l in reps[k]]
            out.append(None if not P else
                       -lr * tau_eff * sum(sm.PI[k] * reps[k][l][0] for k in P) / sum(sm.PI[k] for k in P))
        return out
    outage, depart = setup(world)
    sm.e6b("plugin", seed, 200, outage, depart, server_lr=None if hp[1] == 1.0 and hp[2] == 0.0 else hp[1],
           server_mom=None if hp[1] == 1.0 and hp[2] == 0.0 else hp[2], plugin=nova)
    return a, block_tau2(core, S0, train), block_tau2(core, last["S"], train), [int(np.prod(s.shape)) for s in S0]


if __name__ == "__main__":
    from multiprocessing import Pool
    if sys.argv[1] == "run":
        h.main(["FedNova+deep"], WORLD_NAMES, ref="FedNova", seed0=SEEDS[0], out="results/wp3_deepnet.json",
               tag="WP3 deeper net dose-response")
    elif sys.argv[1] == "tau":
        best = json.load(open("results/wp3_deepnet.json"))["best"]
        jobs = [(w, sd, tuple(best[f"{w}|FedNova"])) for w in WORLD_NAMES for sd in SEEDS]
        with Pool(os.cpu_count()) as pool:
            res = {a[:2]: (t0, t1, D) for a, t0, t1, D in pool.imap_unordered(tau_job, jobs)}
        out = {}
        for w in WORLD_NAMES:
            D = np.array(res[(w, SEEDS[0])][2])
            row = {}
            for i, when in enumerate(("start", "end")):
                t = np.array([res[(w, sd)][i] for sd in SEEDS])
                row[when] = dict(blocks=t.mean(0).tolist(),
                                 low=np.average(t[:, :TOP_LOWEST], 1, D[:TOP_LOWEST]).tolist(),
                                 top=np.average(t[:, TOP_LOWEST:], 1, D[TOP_LOWEST:]).tolist())
            out[w] = row
            print(f"{w:11s} " + "  ".join(f"{when}: tau_low^2 {np.mean(row[when]['low']):.3e} tau_top^2 "
                                          f"{np.mean(row[when]['top']):.3e}" for when in ("start", "end")), flush=True)
        json.dump(out, open("results/wp3_tau.json", "w"))
