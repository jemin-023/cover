"""d8_run.py - D8 COVER+NR (no-regret step-0 gate) on GPT-2 small. Prereg: research/d8/2026-12-12_alike/prereg_nr_gpt2.md.
Edits NO frozen file: imports fedlora (e5e4be07), fedlora_dc (58f75c32), dc_arms (047ac69c) and calls them unchanged.

COVER+NR = a pre-training probe + a gate:
  probe  every client computes NB = 16 minibatch B-gradients (all 12 blocks, full depth) at B = 0 after the FFA-LoRA sketch, from
         its own RNG stream [seed, 5] (the stream of the frozen fedlora.tau2 Step-0 probe). The training run never reads this
         stream, and the probe changes neither theta nor A of the run (the run calls set_sketch itself), so the NR training run IS
         the chosen arm's run.
  stat   R = sum_{b<10} tau2_b / sum_{b<10} mu2_b on the 10 blocks below the weak clients' LOWEST (the blocks only COVER trains on
         weak clients); tau2_b = mean_k <h1_k - mean h1, h2_k - mean h2> / D_b (cross-fitted between-client heterogeneity of the
         half-means h1, h2 over 8 + 8 minibatches), mu2_b = ||(mean h1 + mean h2)/2||^2 / D_b: exactly fedlora.tau2.
  gate   R > KAPPA_G = 1.0 -> COVER-rtr2-r0-clip (SAFE2, hp (1.0, 0.5)); else FedAvg-n (plain, hp (1.0, 0.0)). lr0 0.2, T 40.
  Secondary statistic G = cross-fitted ||mean_weak - mean_strong||^2 / mu2 on the same blocks (logged, not used).
The per-block Gram matrix of the 5 x 16 probe gradients is saved (d8gram_<world>_<seed>.npy, float64, (12, 80, 80)) so every
statistic can be recomputed offline (stats_from_gram).

  python code/lm/d8_run.py probe --tag d8p --worlds X H S1 Q QX --seeds 301..316 [--node n --workers N --worker i]
  python code/lm/d8_run.py run   --tag d8f --worlds H S1 --arms COVER-rtr2-r0-clip FedNova-clip FedAvg-n --seeds 301..316 [--T 40]
  python code/lm/d8_run.py selftest        (CPU, model-free: stats_from_gram == direct formulas on random vectors)
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np                      # noqa: E402

KAPPA_G = 1.0
NB = 16
SAFE2, NOVA, NAIVE = "COVER-rtr2-r0-clip", "FedNova-clip", "FedAvg-n"
HP = {SAFE2: (1.0, 0.5), NAIVE: (1.0, 0.0), (NOVA, "X"): (0.3, 0.5), (NOVA, "other"): (1.0, 0.5)}
LR0, DECAY = 0.2, 20.0


def hp_of(arm, world):
    if arm == NOVA:
        return HP[(NOVA, "X" if world == "X" else "other")]
    return HP[arm]


def stats_from_gram(gram, K=5, nb=NB, low=10, weak=(3, 4), D=None):
    """gram: (L, K*nb, K*nb) inner products of the probe vectors (client-major, then minibatch). Returns R, G, per-block tau2/mu2
    (unnormalised by D unless D given). h1_k = mean of minibatches 0..nb/2-1 of client k, h2_k = mean of the rest."""
    n = K * nb
    hb = nb // 2

    def vec(k, half):
        a = np.zeros(n)
        a[k * nb + half * hb: k * nb + (half + 1) * hb] = 1.0 / hb
        return a
    H1 = np.array([vec(k, 0) for k in range(K)])          # (K, n) coefficient vectors
    H2 = np.array([vec(k, 1) for k in range(K)])
    C1, C2 = H1 - H1.mean(0), H2 - H2.mean(0)
    M = 0.5 * (H1.mean(0) + H2.mean(0))
    strong = [k for k in range(K) if k not in weak]
    D1 = H1[list(weak)].mean(0) - H1[strong].mean(0)
    D2 = H2[list(weak)].mean(0) - H2[strong].mean(0)
    tau2, mu2, gap = [], [], []
    for b in range(gram.shape[0]):
        Gm = gram[b]
        tau2.append(float(np.einsum("ki,ij,kj->", C1, Gm, C2)) / K)
        mu2.append(float(M @ Gm @ M))
        gap.append(float(D1 @ Gm @ D2))
    tau2, mu2, gap = np.array(tau2), np.array(mu2), np.array(gap)
    if D is not None:
        tau2, mu2, gap = tau2 / D, mu2 / D, gap / D
    return dict(R=float(tau2[:low].sum() / mu2[:low].sum()), G=float(gap[:low].sum() / mu2[:low].sum()),
                R_top=float(tau2[low:].sum() / mu2[low:].sum()), tau2=tau2.tolist(), mu2=mu2.tolist(), gap=gap.tolist())


def gate(R):
    return SAFE2 if R > KAPPA_G else NAIVE


def selftest():
    rg = np.random.default_rng(0)
    K, nb, L, D = 5, NB, 3, 50
    V = rg.normal(size=(K, nb, L, D)) + rg.normal(size=(K, 1, L, D)) * 0.7
    vecs = V.transpose(2, 0, 1, 3).reshape(L, K * nb, D)
    gram = np.einsum("lid,ljd->lij", vecs, vecs)
    s = stats_from_gram(gram, K, nb, low=2, D=D)
    h1, h2 = V[:, : nb // 2].mean(1), V[:, nb // 2:].mean(1)            # (K, L, D)
    c1, c2 = h1 - h1.mean(0), h2 - h2.mean(0)
    t2 = (c1 * c2).sum(2).mean(0) / D
    m2 = 0.25 * ((h1.mean(0) + h2.mean(0)) ** 2).sum(1) / D
    d1 = h1[3:].mean(0) - h1[:3].mean(0); d2 = h2[3:].mean(0) - h2[:3].mean(0)
    gp = (d1 * d2).sum(1) / D
    assert np.allclose(s["tau2"], t2) and np.allclose(s["mu2"], m2) and np.allclose(s["gap"], gp)
    assert abs(s["R"] - t2[:2].sum() / m2[:2].sum()) < 1e-12 and abs(s["G"] - gp[:2].sum() / m2[:2].sum()) < 1e-12
    assert gate(1.0) == NAIVE and gate(1.0000001) == SAFE2
    print("selftest ok: stats_from_gram == direct fedlora.tau2 formulas (tau2, mu2, weak gap); gate threshold strict at 1.0")


def probe_gram(fed, pools, world, seed, nb=NB):
    """the COVER+NR probe: per-block Gram matrix (L, K*nb, K*nb) of the clients' minibatch B-gradients at B = 0 after the sketch."""
    import torch
    import fedlora as FL
    import fedlora_dc as FD
    rho, _ = FD.setup_world(world)
    train, _ = FL.make_world(pools, rho, seed)
    fed.set_sketch(train, np.random.default_rng([seed, 2]))
    theta = fed.zeros()
    rng = np.random.default_rng([seed, 5])
    vecs = []
    for k in range(FL.K):
        for _ in range(nb):
            g = fed.grads(theta, train[k], rng.integers(0, len(train[k]), FL.BATCH), 0)
            vecs.append(torch.stack([torch.cat([g[3 * l + j].flatten() for j in range(3)]) for l in range(FL.L)]).double())
    V = torch.stack(vecs, 1)                                            # (L, K*nb, D)
    gram = torch.einsum("lid,ljd->lij", V, V).cpu().numpy()
    return gram, int(V.shape[2])


def seeds_of(args):
    out = []
    for s in args.seeds:
        out += list(range(int(s.split("..")[0]), int(s.split("..")[1]) + 1)) if ".." in s else [int(s)]
    return out


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["probe", "run", "selftest"])
    ap.add_argument("--tag", default="d8")
    ap.add_argument("--node", default="")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--worlds", nargs="+", default=["X"])
    ap.add_argument("--arms", nargs="+", default=[SAFE2])
    ap.add_argument("--seeds", nargs="+", default=["301..316"])
    ap.add_argument("--T", type=int, default=40)
    args = ap.parse_args()
    if args.cmd == "selftest":
        selftest()
        return
    import torch
    import fedlora as FL
    import fedlora_dc as FD
    FD.check_frozen()
    os.makedirs(FL.RES, exist_ok=True)
    out_path = os.path.join(FL.RES, f"{args.tag}_w{args.node}{args.worker}.jsonl")
    done = set()
    for f in os.listdir(FL.RES):
        if f.startswith(args.tag + "_w") and f.endswith(".jsonl"):
            for line in open(os.path.join(FL.RES, f)):
                r = json.loads(line)
                done.add((r["world"], r["arm"].removesuffix("+PP2"), r["seed"]))
    pools = FL.load_pools()
    fed = FL.Fed()
    out = open(out_path, "a")
    if args.cmd == "probe":
        jobs = [(w, "PROBE", s) for w in args.worlds for s in seeds_of(args)]
    else:
        jobs = [(w, a, s) for w in args.worlds for a in args.arms for s in seeds_of(args)]
    jobs = [j for i, j in enumerate(jobs) if i % args.workers == args.worker and j not in done]
    print(f"[d8 {args.cmd} w{args.worker}] {len(jobs)} jobs", flush=True)
    for (w, a, sd) in jobs:
        t0 = time.time()
        if args.cmd == "probe":
            gram, Dd = probe_gram(fed, pools, w, sd)
            np.save(os.path.join(FL.RES, f"d8gram_{w}_{sd}.npy"), gram)
            st = stats_from_gram(gram, FL.K, NB, D=Dd)
            row = dict(world=w, arm="PROBE", seed=sd, nb=NB, D=Dd, gate=gate(st["R"]), kappa_g=KAPPA_G,
                       secs=time.time() - t0, **st)
            out.write(json.dumps(row) + "\n")
            out.flush()
            print(f"[d8 probe] {w} seed {sd}: R {st['R']:.3f} G {st['G']:.3f} R_top {st['R_top']:.3f} -> {row['gate']}  "
                  f"{row['secs']:.0f}s", flush=True)
        else:
            rows = FD.run_ref(fed, pools, w, a, sd, hp_of(a, w), args.T, LR0, DECAY)
            for r in rows:
                out.write(json.dumps(r) + "\n")
            out.flush()
            print(f"[d8 run] {w} {a} seed {sd}: plain {rows[0]['xent']:.4f} PP2 {rows[1]['xent']:.4f}  {time.time() - t0:.0f}s",
                  flush=True)


if __name__ == "__main__":
    main()
