"""D4 / second-moment sketch diagnostic (CPU, no training). FFA-LoRA freezes A (R = 8 input-space directions per
module); every client can only move its module weights inside span(A). Compare, on HELD-OUT batches, the share of each
client's dense base-weight gradient energy captured by
  mean   : A = top-R left singular vectors of sum_k pi_k G_k            (current harness, fedlora.set_sketch)
  second : A = top-R eigenvectors of  sum_k pi_k G_k G_k^T              (proposed; keeps directions that cancel in the sum)
  random : A = random orthonormal rows                                   (FFA-LoRA default)
Captured share e_k(A) = sum_modules ||A G'_k||^2 / sum ||G'_k||^2; also the share of the mean held-out gradient.
World X / S1, seed 400 (D4 dev block), sketch batch NS sequences per client (harness: 8), held-out 2 x 8 sequences."""
import json, os, sys, time
import numpy as np, torch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "code", "lm"))
import fedlora as FLm
torch.set_num_threads(int(os.environ.get("THREADS", "4")))
K, L, R = FLm.K, FLm.L, FLm.R
PI = FLm.PI

def dense_grads(fed, data, idx):
    Ws = [w for l in range(L) for w in fed.W[l]]
    for w in Ws: w.requires_grad_(True)
    gs = torch.autograd.grad(fed.loss(fed.ids(data[idx])), Ws)
    for w in Ws: w.requires_grad_(False)
    return [g.detach().float() / FLm.LOSS_SCALE for g in gs]          # (in, out) per module, 36 modules

def sketches(G, gen):
    out = {"mean": [], "second": [], "random": []}
    for m in range(len(G[0])):
        Gm = sum(PI[k] * G[k][m] for k in range(K))
        U, _, _ = torch.linalg.svd(Gm, full_matrices=False)
        out["mean"].append(U[:, :R].T.contiguous())
        M2 = sum(PI[k] * G[k][m] @ G[k][m].T for k in range(K))
        ev, V = torch.linalg.eigh(M2.double())
        out["second"].append(V[:, -R:].T.float().contiguous())
        Q, _ = torch.linalg.qr(torch.randn(Gm.shape[0], R, generator=gen))
        out["random"].append(Q.T.contiguous())
    return out

def captured(A, Gs, mods):
    num = sum(float((A[m] @ Gs[m]).pow(2).sum()) for m in mods)
    den = sum(float(Gs[m].pow(2).sum()) for m in mods)
    return num / den

if __name__ == "__main__":
    t0 = time.time()
    NS = int(os.environ.get("NS", "8"))
    fed = FLm.Fed(dev="cpu", amp=False, compile_model=False)
    fed.set(fed.zeros())
    pools = FLm.load_pools()
    groups = {"lower": [m for m in range(3 * L) if m // 3 < 10], "top": [m for m in range(3 * L) if m // 3 >= 10],
              "all": list(range(3 * L))}
    res = {"NS": NS, "seed": 400}
    for world in sys.argv[1:] or ["X", "S1"]:
        train, _ = FLm.make_world(pools, FLm.WORLDS[world], 400)
        rng = np.random.default_rng([400, 2])
        G = [dense_grads(fed, train[k], rng.choice(len(train[k]), NS, replace=False)) for k in range(K)]
        A = sketches(G, torch.Generator().manual_seed(400))
        del G
        hrng = np.random.default_rng([400, 21])
        rows = {}
        Hs = []
        for k in range(K):
            H = [dense_grads(fed, train[k], hrng.integers(0, len(train[k]), 8)) for _ in range(2)]
            Hk = [(a + b) / 2 for a, b in zip(*H)]
            Hs.append(Hk)
            for name in A:
                for gname, mods in groups.items():
                    rows.setdefault(f"{name}/{gname}", []).append(captured(A[name], Hk, mods))
        Hbar = [sum(PI[k] * Hs[k][m] for k in range(K)) for m in range(3 * L)]
        print(f"[{world}] NS={NS}: held-out captured energy share per client (0..4; 3,4 = weak) | of the mean gradient")
        for key, v in rows.items():
            name, gname = key.split("/")
            mean_cap = captured(A[name], Hbar, groups[gname])
            rows[key] = dict(per_client=v, mean_grad=mean_cap)
            print(f"   {name:6s} {gname:5s}: " + " ".join(f"{x:.3f}" for x in v) + f" | mean {mean_cap:.3f}")
        # variance-decomposition identity check (exact algebra): sum pi ||A H_k||^2 = ||A Hbar||^2 + sum pi ||A (H_k - Hbar)||^2
        Am = A["second"]
        lhs = sum(PI[k] * sum(float((Am[m] @ Hs[k][m]).pow(2).sum()) for m in range(3 * L)) for k in range(K))
        rhs = sum(float((Am[m] @ Hbar[m]).pow(2).sum()) for m in range(3 * L)) + sum(
            PI[k] * sum(float((Am[m] @ (Hs[k][m] - Hbar[m])).pow(2).sum()) for m in range(3 * L)) for k in range(K))
        print(f"   identity check: {lhs:.6e} vs {rhs:.6e} (rel {abs(lhs - rhs) / lhs:.1e})   ({time.time() - t0:.0f} s)", flush=True)
        res[world] = rows
        del Hs, Hbar
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"sketch_diag_ns{NS}.json"), "w"), indent=1)
