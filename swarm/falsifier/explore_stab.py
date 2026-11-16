"""Exploratory (NOT a claim): blow-up frontier in (eta_s, beta) vs the MEAN-dynamics spectral radius.
If blow-ups start where the mean map is still contracting, the random (tau_eff/a-amplified, partial-participation)
second moment, not the mean, sets the edge.  World: GPT-2 constants, L=4 blocks (top 2 reachable by weak), d=2."""
import json
import numpy as np
from m0_sim import make_world, Algo, simulate, mean_fixed_point

LR = 0.05


def mean_radius(w, arm, eta_s, beta):
    _, B = mean_fixed_point(w, arm.removesuffix("-clip"), lr=LR)
    Bs = B.sum(0)
    P = w.P
    I = np.eye(P)
    # m' = beta m - lr Bs th ; th' = th + eta_s m'
    M = np.block([[I - eta_s * LR * Bs, eta_s * beta * I], [-LR * Bs, beta * I]])
    return float(np.abs(np.linalg.eigvals(M)).max())


out = []
for noise in ("gauss", "t3"):
    w = make_world(seed=1000, L=4, d=2, top_k=2, gamma=0.3, h_het=0.5, sigma=1.0, noise=noise)
    for beta in (0.0, 0.5, 0.9):
        for eta_s in (1, 2, 3, 4, 5, 6, 8, 10, 14):
            for arm in ("COVER", "COVER-clip", "FedNova", "FedNova-clip"):
                rad = mean_radius(w, arm, eta_s, beta)
                r = simulate(w, Algo(arm=arm, lr0=LR, eta_s=eta_s, beta=beta), T=2000, S=200, seed=1500,
                             engine="exact" if noise == "gauss" else "step", keep_traj=False)
                row = dict(noise=noise, beta=beta, eta_s=eta_s, arm=arm, mean_radius=rad,
                           blow=float(r["blown"].mean()),
                           med_blow_t=float(np.median(r["blow_t"][r["blown"]])) if r["blown"].any() else None,
                           excess=r["stat_excess"])
                out.append(row)
                print(f"{noise} beta={beta} eta_s={eta_s} {arm:12s} mean_radius={rad:.4f} blow={row['blow']:.3f} "
                      f"med_t={row['med_blow_t']} excess={row['excess']:.3e}", flush=True)
json.dump(out, open("explore_stab.json", "w"), indent=1)
