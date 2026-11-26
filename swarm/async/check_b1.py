"""check_b1.py — numerical check of Theorem B1 (async fixed point, 02_math/11 §B) in exact M0.
Noiseless, no crashes/offline, constant local lr, small server step, time-averaged server model over the second half.
Prediction: omega_k ∝ c_k Lam_k phibar_k(eta h), Lam_k ∝ 1/E[job duration_k] (renewal), c = per-report weight.
Seeds: world 8120, run 8121 (dev block 8100-8199)."""
import os
for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
import numpy as np
import asim
from asim import World, GPT2, PI, V, COMM

S = 300
LR = 0.2
H = 0.6
a_vec = np.array([8, 4, 2, 2, 1])
c = dict(GPT2, p=np.ones(5), q=np.zeros(5))


def phi(a, x):
    return (1 - (1 - x) ** a) / (a * x)


Ed = a_vec / V + COMM
lam = (1 / Ed) / (1 / Ed).sum()
ph = phi(a_vec, LR * H)
print("Lam (predicted report fractions):", np.round(lam, 4))
print("phi_a(eta h):", np.round(ph, 4))
for w, cw in (("pi", np.ones(5)), ("htk", PI / lam), ("sync-pi formula (for contrast)", None)):
    wd = World("X", S, 8120, h=H, hhet=0.0, c=c)
    wd.lam = lam
    if cw is None:
        om = PI * ph / (PI * ph).sum()
        thp = np.einsum("k,skd->sd", om, wd.th)
        print(f"{w:32s} omega={np.round(om, 4)}  predicted F-F*={np.mean(wd.F(thp) - wd.Fstar):.6f}")
        continue
    om = cw * lam * ph
    om = om / om.sum()
    thp = np.einsum("k,skd->sd", om, wd.th)
    r = asim.run_async(wd, 0.02, 0.0, 8121, rule=a_vec, w=w, M=3, ns=0.0, T=300.0, dt=0.01, lr_const=LR,
                       offline=False, avg_from=150.0)
    tha = r["th_avg"]
    Fp = np.mean(wd.F(thp) - wd.Fstar)
    Fl = np.mean(wd.F(tha) - wd.Fstar)
    rel = np.linalg.norm(tha - thp) / np.linalg.norm(thp - wd.thstar)
    print(f"{w:32s} omega={np.round(om, 4)}  report_frac={np.round(r['report_frac'], 4)}  "
          f"predicted F-F*={Fp:.6f}  literal={Fl:.6f}  |th_lit-th_pred|/|th_pred-th*|={rel:.4f}")
