"""D4 / COVER-LS diagnostic (CPU, no training): how redundant are the token positions of one sequence for the LoRA-B
gradient? For each sequence i: g_full (loss on all N = 127 positions), and two DISJOINT random position subsets of size
m (m = 32 and m = 8). Estimators (finite population, sampling without replacement):
  E||g_A - g_B||^2 = 2 S_i^2 / m          (disjoint subsets)  ->  kappa = E_i S_i^2
  sigma_b^2 = Var_i(g_full)  (between sequences, unbiased sample variance)
Then a = sigma_b^2 - kappa/N, r = kappa / (N a), and the optimal fraction / gain of theory_ls.md for a step whose LM
head is a fraction H of its cost (eta = H/(1-H)). World X and S1, seed 400 (D4 dev block), full depth, B = 0."""
import json, os, sys, time
import numpy as np, torch, torch.nn.functional as F
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "code", "lm"))
import fedlora as FLm
torch.set_num_threads(int(os.environ.get("THREADS", "4")))
NSEQ = int(os.environ.get("NSEQ", "24"))

def run(world, seed, fed, pools, out):
    train, _ = FLm.make_world(pools, FLm.WORLDS[world], seed)
    fed.set_sketch(train, np.random.default_rng([seed, 2]))
    fed.set(fed.zeros())
    tr = [b for l in range(FLm.L) for b in fed.B[l]]
    rng = np.random.default_rng([seed, 11])
    res = {}
    for k in range(FLm.K):
        gfull, d32, d8 = [], [], []
        for b in tr: b.requires_grad_(True)
        for i in rng.choice(len(train[k]), NSEQ, replace=False):
            ids = fed.ids(train[k][i:i + 1])
            logits = fed.model(input_ids=ids).logits[0, :-1].float()
            ce = F.cross_entropy(logits, ids[0, 1:], reduction="none")          # (N,)
            N = ce.shape[0]
            perm = rng.permutation(N)
            def g(pos):
                gs = torch.autograd.grad(ce[pos].mean(), tr, retain_graph=True)
                return torch.cat([x.flatten() for x in gs]).double()
            gfull.append(g(np.arange(N)))
            d32.append(float((g(perm[:32]) - g(perm[32:64])).pow(2).sum()))
            d8.append(float((g(perm[64:72]) - g(perm[72:80])).pow(2).sum()))
        for b in tr: b.requires_grad_(False)
        G = torch.stack(gfull)
        sb2 = float(G.var(0, unbiased=True).sum())
        k32, k8 = 32 * np.mean(d32) / 2, 8 * np.mean(d8) / 2
        a = sb2 - k32 / N
        r = k32 / (N * a) if a > 0 else float("inf")
        res[k] = dict(sigma_b2=sb2, kappa_m32=k32, kappa_m8=k8, a=a, r=r, N=N)
        print(f"  [{world}] client {k}: sigma_b^2 {sb2:.4e}  kappa(m=32) {k32:.4e}  kappa(m=8) {k8:.4e}  "
              f"(ratio {k8 / k32:.2f}, law predicts 1)  a {a:.4e}  r {r:.4f}", flush=True)
    out[world] = res

if __name__ == "__main__":
    t0 = time.time()
    fed = FLm.Fed(dev="cpu", amp=False, compile_model=False)
    pools = FLm.load_pools()
    out = {"seed": 400, "NSEQ": NSEQ}
    for w in sys.argv[1:] or ["X", "S1"]:
        run(w, 400, fed, pools, out)
        print(f"  ({w} done {time.time() - t0:.0f} s)", flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ls_diag.json"), "w"), indent=1)
