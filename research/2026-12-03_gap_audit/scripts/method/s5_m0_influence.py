"""S5: in M0 with the GPT-2 law, compare the LM10 per-round share metric (rho_k, pull_k) with the fixed-point weight
omega_k (what 'dominating the result' means) and with outcome gains; clip kappa 2 vs 1.15; noise on/off; an outlier
client 0 under perfectly fair conditions. Exploratory (seeds >= 20000)."""
import numpy as np, sys, time
sys.path.insert(0, ".")
import m0sim as M
S = 300
np.set_printoptions(precision=3, suppress=True)
def row(W, arm, seed, label, **kw):
    t0 = time.time()
    out = M.run(W, arm, seed, **kw)
    r, p = M.rho(out)
    om, tot = M.influence(W, arm, seed, **kw)
    oms, _ = M.influence(W, arm, seed, dirs="stiff", **kw)
    omf, _ = M.influence(W, arm, seed, dirs="flat", **kw)
    F0 = W.Fk(np.zeros_like(out["tail"])); F1 = W.Fk(out["tail"])
    g = (F0 - F1).mean(0)
    Fpi = (F1.mean(1) - W.Fk(W.thstar).mean(1)).mean()
    print(f"{label:38s} rho {r}  pull {p}\n{'':38s} omega(all) {om} (sum {tot:.2f})  omega(stiff) {oms}  omega(flat) {omf}\n"
          f"{'':38s} gain share G_k {g / g.sum()}  excess F_pi {Fpi:.4f}   [{time.time() - t0:.0f}s]", flush=True)
W = M.World(S, 20000)
print("== A. X-like world, GPT-2 law (target omega = 0.2 each)")
for arm, kw in (("FedAvg-n", {}), ("FedNova-clip", {}), ("COVER", {}), ("COVER-clip", {}), ("COVER-clip", dict(kappa=1.15)),
                ("COVER-rtr2-r0-clip", {})):
    row(W, arm, 20001, f"{arm} k={kw.get('kappa', 2.0)}", **kw)
print("\n== B. same, NO gradient noise (how much of the weak pull is minibatch noise?)")
for arm in ("COVER", "COVER-clip"):
    row(W, arm, 20001, f"{arm} noise=0", noise=0.0)
print("\n== C. perfectly fair process (equal 10 steps, full participation), client 0's domain 3x farther (outlier)")
Wo = M.World(S, 20002, off_scale=(3, 1, 1, 1, 1))
row(Wo, "COVER", 20003, "COVER equal steps, full part., outlier 0", equal_steps=10, full_part=True)
row(Wo, "COVER-clip", 20003, "COVER-clip same", equal_steps=10, full_part=True)
print("\n== D. same fair process, client 0 NOT an outlier (control)")
row(W, "COVER", 20003, "COVER equal steps, full part.", equal_steps=10, full_part=True)
