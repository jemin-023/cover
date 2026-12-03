"""D4 diagnostic (no training, CPU): where does between-client heterogeneity of the B-gradient sit across the R = 8
LoRA columns (A rows, ordered by the FFA sketch's singular values), compared with minibatch noise? At the start point
(B = 0), world X / H / S1, seed 400 (D4 block, diagnostic only). Crossed half-means remove the noise bias of the
heterogeneity estimate (same estimator as fedlora.tau2, kept per column and per client)."""
import json, os, sys, time
import numpy as np, torch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "code", "lm"))
import fedlora as FLm
torch.set_num_threads(int(os.environ.get("THREADS", "4")))
K, L, R = FLm.K, FLm.L, FLm.R
NB = int(os.environ.get("NB", "16"))
SEED = int(os.environ.get("SEED", "400"))

def col_stats(fed, pools, world, seed):
    train, _ = FLm.make_world(pools, FLm.WORLDS[world], seed)
    fed.set_sketch(train, np.random.default_rng([seed, 2]))
    theta = fed.zeros()
    rng = np.random.default_rng([seed, 5])
    het = np.zeros((K, L, R)); noise = np.zeros((K, L, R)); halves = []
    for k in range(K):
        gs = []
        for _ in range(NB):
            g = fed.grads(theta, train[k], rng.integers(0, len(train[k]), FLm.BATCH), 0)
            # per layer: concatenate the 3 B matrices (out_j x R) along out -> (sum out, R)
            gs.append(torch.stack([torch.cat([g[3 * l + j] for j in range(3)], 0) for l in range(L)]).double())
        G = torch.stack(gs)                                    # (NB, L, 3840, R)
        halves.append((G[: NB // 2].mean(0), G[NB // 2:].mean(0)))
        noise[k] = G.var(0, unbiased=True).sum(1).numpy()      # per-minibatch noise energy per (layer, column)
    h1 = torch.stack([a for a, _ in halves]); h2 = torch.stack([b for _, b in halves])
    c1, c2 = h1 - h1.mean(0), h2 - h2.mean(0)
    het = (c1 * c2).sum(2).numpy()                              # (K, L, R): crossed estimate of ||mu_k - mu_bar||^2
    return het, noise

def summarise(world, het, noise, out):
    weak, strong = [3, 4], [0, 1, 2]
    rows = {}
    for name, ls in (("lower (0-9)", range(0, 10)), ("top (10-11)", range(10, 12)), ("all", range(L))):
        hw = het[weak][:, list(ls)].sum((0, 1)); nw = noise[weak][:, list(ls)].sum((0, 1))
        hs = het[strong][:, list(ls)].sum((0, 1))
        cum_h = np.cumsum(hw) / hw.sum() if hw.sum() > 0 else np.full(R, np.nan)
        cum_n = np.cumsum(nw) / nw.sum()
        rows[name] = dict(weak_het=hw.tolist(), weak_noise=nw.tolist(), strong_het=hs.tolist(),
                          cum_weak_het=cum_h.tolist(), cum_weak_noise=cum_n.tolist(), snr=(hw / nw).tolist())
        print(f"  [{world}] {name}: weak het per column  " + " ".join(f"{v:9.2e}" for v in hw))
        print(f"  [{world}] {name}: weak noise per column" + " ".join(f"{v:9.2e}" for v in nw))
        print(f"  [{world}] {name}: het/noise            " + " ".join(f"{v:9.3f}" for v in hw / nw))
        print(f"  [{world}] {name}: cum share het | noise " + " ".join(f"{a:.2f}|{b:.2f}" for a, b in zip(cum_h, cum_n)))
    out[world] = rows

if __name__ == "__main__":
    t0 = time.time()
    fed = FLm.Fed(dev="cpu", amp=False, compile_model=False)
    pools = FLm.load_pools()
    out = {"seed": SEED, "NB": NB}
    for world in sys.argv[1:] or ["X", "H", "S1"]:
        het, noise = col_stats(fed, pools, world, SEED)
        summarise(world, het, noise, out)
        print(f"  ({world} done, {time.time() - t0:.0f} s)", flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"gpt2_column_diag{'' if SEED == 400 else SEED}.json"), "w"), indent=1)
