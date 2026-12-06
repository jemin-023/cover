"""Phase 1: share of each domain's TRAIN data held only by the weak devices (clients 3, 4), per GPT-2 world.
Reproduces the counting in code/lm/fedlora.py make_world (n_own = round(rho*N_k); the mixture part is spread evenly
over the 5 domains, remainder blocks assigned at random, so counts here are exact up to +-1 block per client).
This is the floor theory's quantity (data of a domain that only uncovered clients hold), the x-axis for the gain.
Usage: py -3 -I p1_weak_share.py"""
import numpy as np
D = ["news", "wiki", "dialog", "legal", "code"]
WEAK = [3, 4]
WORLDS = {"X": (1.0, [2000, 800, 600, 400, 200]), "H": (0.5, [2000, 800, 600, 400, 200]),
          "S1": (0.0, [2000, 800, 600, 400, 200]), "Q": (0.5, [2400, 400, 400, 400, 400]),
          "QX": (1.0, [2400, 400, 400, 400, 400])}
# COVER-rtr2-r0-clip - FedNova-clip, mean F_pi (LM9 for X/H/S1: p1_verify_lm9.out; LM10 for Q/QX: lm10_analysis.txt
# secondary for Q, b6_oracle_baselines.out final HL for QX)
GAIN = {"X": -0.1654, "H": +0.0123, "S1": +0.0158, "Q": +0.0092, "QX": -0.162}
for w, (rho, n) in WORLDS.items():
    held = np.zeros((5, 5))                      # held[client, domain]
    for k in range(5):
        own = round(rho * n[k])
        held[k, k] += own
        held[k] += (n[k] - own) / 5
    tot = held.sum(0)
    weak = held[WEAK].sum(0) / tot
    print(f"{w:3s} rho={rho:.1f}  weak-only share: " + "  ".join(f"{d}:{s:.2f}" for d, s in zip(D, weak))
          + f"  | weak domains legal+code {held[WEAK][:, 3:].sum() / tot[3:].sum():.2f}"
          + f"  | COVER - FedNova-clip {GAIN[w]:+.3f}")
