"""P4: one malicious weak client (client 4). Prediction (PHASE1 §5, before this run): it hurts COVER/SAFE2 more than
FedNova-clip (TOP), because full depth gives it every block; bounded by clip + trust region, not neutralised. [toy only]
Setting as p3_dropout (shared 2, lr0 0.3, noise 0.3; server (1.0, 0.5) for COVER/SAFE2, (0.3, 0.5) for TOP as GPT-2's
FedNova-clip in X, TOP@1 = TOP at (1.0, 0.5); FedAvg-n (1.0, 0.0)). Seeds 2200-2299.
Attacks: scale5 (report x5, = claims 1/5 of its steps), flip (sign-flipped report), target (pushes the model along a
fixed random direction at 3x its honest report norm, on every block it trains).
Measures, paired with the no-attack run of the same arm and seed:
  dH   = change in the honest clients' mean test loss (clients 0-3), relative to no attack
  pull = displacement of the final model along the target direction (target attack), in units of the arm's own
         no-attack distance to the mean of the client optima (arm-dependent denominator, so read with raw)
  raw  = the same displacement in absolute units (comparable across arms)
Usage: py -3 -I p4_attack.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from ftoy import make_world, run
KW = dict(lr0=0.3, noise=0.3)
SEEDS = range(2200, 2300)
ARMS = ["TOP", "TOP@1", "COVER", "SAFE2", "FEDAVG"]
HPS = {"TOP": (0.3, 0.5), "TOP@1": (1.0, 0.5), "COVER": (1.0, 0.5), "SAFE2": (1.0, 0.5), "FEDAVG": (1.0, 0.0)}
W = {s: make_world(s, shared=2.0, low_all=1.0) for s in SEEDS}
hp = lambda a: HPS[a]
base = {a: [run(W[s], a.split("@")[0], s, hp=hp(a), return_theta=True, **KW) for s in SEEDS] for a in ARMS}
for att in ("scale5", "flip", "target"):
    print(f"== attack {att} by weak client 4")
    for a in ARMS:
        R = [run(W[s], a.split("@")[0], s, hp=hp(a), attack=att, return_theta=True, **KW) for s in SEEDS]
        dH, pull, raw, expl = [], [], [], 0
        for r, b, s in zip(R, base[a], SEEDS):
            expl += (not np.isfinite(r["Fmax"])) or r["Fmax"] > 2 * r["F0"]
            h1, h0 = np.mean(r["pc"][:4]), np.mean(b["pc"][:4])
            dH.append((h1 - h0) / h0 if np.isfinite(h1) else np.inf)
            if att == "target" and np.isfinite(h1):
                xs = W[s]["opt"].mean(0)
                dd = float(((r["x"] - b["x"]) * b["tgt_dir"]).sum())
                raw.append(dd)
                pull.append(dd / max(np.linalg.norm(b["x"] - xs), 1e-9))
        dH = np.array(dH); fin = np.isfinite(dH)
        s = f"   {a:6s} explosive {expl:3d}/100  honest loss change median {np.median(dH[fin]):+7.1%} q90 {np.quantile(dH[fin], .9):+8.1%}"
        if pull:
            s += f"  pull median {np.median(pull):+.3f}  raw median {np.median(raw):+.3f}"
        print(s, flush=True)
