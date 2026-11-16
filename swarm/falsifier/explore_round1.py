"""Exploratory M0 facts, round 1 (NOT claims).  swarm/venv/bin/python swarm/falsifier/explore_round1.py > explore_round1.out
GPT-2 participation/step constants, L=12 blocks, d=2, constant local lr (exact engine), seeds >= 1000."""
import json
import sys
import numpy as np
from m0_sim import make_world, Algo, simulate, mean_fixed_point, GPT2

out = {}
ARMS = ["COVER", "FedNova", "top-same", "full-same"]
LR = 0.02


def ex(w, th):
    return float(w.F(th[None])[0] - w.opt()[1])


print("== (a) mean fixed point bias vs argmin F_pi  (excess F_pi(th_bar)-F*, and relative to F_pi(0)-F*)")
out["a"] = []
for gamma in (0.0, 0.3, 0.8):
    for h in (0.0, 0.5):
        for ws in (1000, 1001, 1002):
            w = make_world(seed=ws, gamma=gamma, h_het=h, sigma=0.0)
            F0 = ex(w, np.zeros(w.P))
            row = dict(gamma=gamma, h_het=h, world=ws, F0=F0)
            for arm in ARMS:
                fp, _ = mean_fixed_point(w, arm, lr=LR)
                row[arm] = ex(w, fp)
            out["a"].append(row)
            print(f"gamma={gamma} h={h} w{ws} F0={F0:.3f} " + " ".join(f"{a}={row[a]:.2e}" for a in ARMS))

print("== (a2) COVER bias with homogeneous H (h=0) vs lr: is it drift (lr) or participation weighting?")
out["a2"] = []
w = make_world(seed=1000, gamma=0.3, h_het=0.5, sigma=0.0)
for lr in (0.001, 0.005, 0.02, 0.05):
    fp, _ = mean_fixed_point(w, "COVER", lr=lr)
    fpu, _ = mean_fixed_point(w, "full-same", lr=lr)
    out["a2"].append(dict(lr=lr, cover=ex(w, fp), fullsame=ex(w, fpu)))
    print(f"lr={lr}: COVER {ex(w, fp):.3e}  full-same {ex(w, fpu):.3e}")

print("== (b) top-only lower-block bias vs heterogeneity tau_low (gamma=0.3, h=0.5, tau_top=1)")
out["b"] = []
for tl in (0.0, 0.25, 0.5, 1.0, 2.0):
    vals = {a: [] for a in ARMS}
    for ws in (1000, 1001, 1002):
        w = make_world(seed=ws, gamma=0.3, h_het=0.5, tau_low=tl, sigma=0.0)
        for arm in ARMS:
            fp, _ = mean_fixed_point(w, arm, lr=LR)
            vals[arm].append(ex(w, fp))
    row = dict(tau_low=tl, **{a: float(np.mean(v)) for a, v in vals.items()})
    out["b"].append(row)
    print(f"tau_low={tl}: " + " ".join(f"{a}={row[a]:.3e}" for a in ARMS))

print("== (c) rho sweep: stationary excess of COVER (exact engine, T=3000, S=200), and top-only FedNova reference")
out["c"] = []
for sig in (0.25, 1.0, 3.0):
    for tl in (0.25, 1.0):
        w = make_world(seed=1000, gamma=0.3, h_het=0.5, tau_low=tl, sigma=sig)
        fn = simulate(w, Algo(arm="FedNova", lr0=LR), T=3000, S=200, seed=1100)["stat_excess"]
        row = dict(sigma=sig, tau_low=tl, FedNova=fn, cover={})
        for rho in (0.1, 0.25, 0.4, 0.55, 0.7035, 0.85, 1.0):
            r = simulate(w, Algo(arm="COVER", rho=rho, lr0=LR), T=3000, S=200, seed=1100)
            row["cover"][rho] = r["stat_excess"]
        out["c"].append(row)
        best = min(row["cover"], key=row["cover"].get)
        print(f"sigma={sig} tau_low={tl}: FedNova {fn:.3e} | COVER " +
              " ".join(f"{k}:{v:.3e}" for k, v in row["cover"].items()) + f" | argmin rho={best}")
        sys.stdout.flush()

print("== (d) (eta_s, beta, lr0, clip) sweep: blow-up fraction (T=2000, S=200, blow=1e6), heavy-tailed t3 and Gauss")
out["d"] = []
grid = [(1.0, 0.0), (0.3, 0.5), (1.0, 0.5), (0.1, 0.9), (1.0, 0.9), (2.0, 0.5), (3.0, 0.0), (5.0, 0.0)]
for noise in ("gauss", "t3"):
    for lr0 in (0.02, 0.05):
        w = make_world(seed=1000, gamma=0.3, h_het=0.5, sigma=1.0, noise=noise)
        for hp in grid:
            for arm in ("COVER", "COVER-clip", "FedNova", "FedNova-clip"):
                r = simulate(w, Algo(arm=arm, lr0=lr0, eta_s=hp[0], beta=hp[1]), T=2000, S=200, seed=1200,
                             engine="exact" if noise == "gauss" else "step", keep_traj=False)
                row = dict(noise=noise, lr0=lr0, eta_s=hp[0], beta=hp[1], arm=arm, blow=float(r["blown"].mean()),
                           excess=r["stat_excess"])
                out["d"].append(row)
                print(f"{noise} lr0={lr0} hp={hp} {arm:12s} blow={row['blow']:.3f} excess={row['excess']:.3e}")
                sys.stdout.flush()

print("== (e) clip binding frequency vs |R_l| and noise (COVER-clip, c=2, lr0=0.02)")
out["e"] = []
for sig in (0.0, 0.25, 1.0, 4.0):
    for noise in ("gauss", "t3"):
        if sig == 0.0 and noise == "t3":
            continue
        w = make_world(seed=1000, gamma=0.3, h_het=0.5, sigma=sig, noise=noise)
        r = simulate(w, Algo(arm="COVER-clip", lr0=LR), T=1000, S=100, seed=1300, keep_traj=False,
                     engine="exact" if noise == "gauss" else "step")
        st = r["stats"]
        fr = {m: (st.get(f"clip_bind_R{m}", 0) / st[f"clip_blocks_R{m}"]) if st.get(f"clip_blocks_R{m}", 0) else None
              for m in range(1, 6)}
        nb = {m: st.get(f"clip_blocks_R{m}", 0) for m in range(1, 6)}
        out["e"].append(dict(sigma=sig, noise=noise, bind_frac=fr, n_blocks=nb))
        print(f"sigma={sig} {noise}: P(clip binds on block | |R_l|=m) " +
              " ".join(f"m{m}:{'-' if v is None else f'{v:.3f}'}" for m, v in fr.items()) +
              "  counts " + str(nb))

json.dump(out, open("explore_round1.json", "w"), indent=1, default=float)
