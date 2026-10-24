"""E16: exactness vs capacity (open problem 11) with FFA-style adapters, from PROJECT_PLAN D2.

Same protocol as smallnet E6a (FedAvg weights, homogeneous compute, all present, 60 rounds).
All four are exactly linear in what is averaged, so aggregation is exact:
  Core      dW = U S V^T, S r x r            (8x8 per layer: 192 params)
  FFA-rand  dW = B A0, A0 random frozen, r=4 (B is m x 4: 544 params)      <- the plan's choice
  FFA-rand8 same, r=8 (1088 params): isolates random vs gradient-informed A at equal size
  FFA-grad  dW = B V^T, V = gradient-SVD row basis, r=8 (B is m x 8: 1088) <- ~ LoRA r=4's 1120
Compare with E6a's FedIT / FedEx-LoRA (LoRA r=4, 1120 params) in results/smallnet_e6a.txt.
"""
import numpy as np
import smallnet as sm


def run(seed, tau, method, rounds=60, lr=0.1):
    W0, train, test, _ = sm.make_world(seed)
    rng = np.random.default_rng(seed + 7)
    U, V = sm.core_bases(W0, train, rng)
    if method == "Core":
        R = [U[l] for l in range(sm.L)]                      # dW = R S Q^T
        Q = [V[l] for l in range(sm.L)]
        P = [np.zeros((U[l].shape[1], V[l].shape[1])) for l in range(sm.L)]
        dW = lambda P_: [R[l] @ P_[l] @ Q[l].T for l in range(sm.L)]
        pg = lambda g, l: R[l].T @ g @ Q[l]
    else:
        if method.startswith("FFA-rand"):
            r = 8 if method == "FFA-rand8" else 4
            A = [rng.normal(size=(r, sm.DIMS[l])) / np.sqrt(sm.DIMS[l]) for l in range(sm.L)]
        else:
            A = [V[l].T for l in range(sm.L)]
        P = [np.zeros((sm.DIMS[l + 1], A[l].shape[0])) for l in range(sm.L)]
        dW = lambda P_: [P_[l] @ A[l] for l in range(sm.L)]
        pg = lambda g, l: g @ A[l].T
    for t in range(rounds):
        new = [np.zeros_like(p) for p in P]
        for k in range(sm.K):
            X, y = train[k]
            Pk = [p.copy() for p in P]
            for _ in range(tau):
                idx = rng.integers(0, len(y), sm.BATCH)
                _, g = sm.loss_grads([W0[l] + d for l, d in enumerate(dW(Pk))], X[idx], y[idx])
                Pk = [Pk[l] - lr * pg(g[l], l) for l in range(sm.L)]
            new = [new[l] + sm.N_FRAC[k] * Pk[l] for l in range(sm.L)]
        P = new
    Ws = [W0[l] + d for l, d in enumerate(dW(P))]
    accs = [sm.accuracy(Ws, *test[k]) for k in range(sm.K)]
    return np.mean(accs), np.min(accs), sum(p.size for p in P)


if __name__ == "__main__":
    print("=== E16: exact adapters at different capacity (FedAvg weights, 60 rounds, 3 seeds) ===")
    print(f"{'tau':>4s} {'method':10s} {'params':>6s} {'mean acc':>9s} {'worst acc':>10s}")
    for tau in (5, 20, 50):
        for m in ("Core", "FFA-rand", "FFA-rand8", "FFA-grad"):
            r = np.array([run(sd, tau, m) for sd in range(3)])
            print(f"{tau:4d} {m:10s} {int(r[0, 2]):6d} {r[:, 0].mean():9.3f} {r[:, 1].mean():10.3f}", flush=True)
