"""diag_V.py -- is EB-DFC's tracked memory variance V_k the true error of the offset memory dh_k?  (S1/X, D=1,
common h).  True centred offset: delta_k = -h (th_k - sum_j pi_j th_j).  Compares E(dh - delta)^2 with mean V at T=40."""
import warnings; warnings.filterwarnings("ignore")
from bsim import *
for wn in ("S1", "X"):
    w = World2(wn, 600, 6000)
    rule, corr = make_bdfc(0.05, "oracle")
    r = run(w, rule, eta_s=0.075, beta=0.5, seed=6001, corr=corr)
    st = r["state"]; pi = w.c["pi"]
    delta = -w.h * (w.th - np.einsum("k,skd->sd", pi, w.th)[:, None, :])
    dh = st["dh"]; dhc = dh - np.einsum("k,skd->sd", pi, dh)[:, None, :]
    err = ((dhc - delta) ** 2).mean(0); V = np.minimum(st["V"], 1e3).mean(0)
    for b, nm in ((0, "top"), (1, "low")):
        print(f"{wn} {nm}: true MSE of memory per client {np.round(err[:, b], 5)}  tracked V {np.round(V[:, b], 5)}"
              f"  tau2 {w.t2[b]:.4g}")
