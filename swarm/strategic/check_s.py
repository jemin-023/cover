"""check_s.py -- literal long-horizon M0 vs the mean-field predictions of 12 (constant local lr, T = 300).
(1) S5: COVER weight of client a, honest vs one-step deviation: predicted nu_a phi_a / sum nu phi (phi by MC of the
    step law at x = lr h), measured by regression over worlds.  (2) S8: DC (EB-DFC) exaggeration, dynamic kappa = 3
    (predicted pi(1+k)/(1+k pi) = .5 at exact DC) and static kappa = 1, 3 (predicted pi(1+k) = .4, .8).
(3) S2: dq_w with tau2 = 0 and claimed v_a = eps equals 1/(1 + eps W).  Seed 8250 (dev block)."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ssim
from dqsim import DQWorld, MVARS
from qsim import GPT2
WS, S, T, LR, H = 8250, 2000, 300, 0.2, 0.6
c = GPT2; K = 5
rng = np.random.default_rng(WS)
n = 400000
U = rng.random((n, K)); a = np.tile(c["s"], (n, 1)).astype(int)
a[:, c["weak"]] = np.floor(c["rho"] * c["s"][c["weak"]] + U[:, c["weak"]]).astype(int)
pres = rng.random((n, K)) < c["p"]; crash = rng.random((n, K)) < c["q"]; f = rng.random((n, K))
a = np.where(crash, np.floor(f * a).astype(int), a); a = np.where(pres, a, 0)
rep = a > 0
pr = c["pi"] * rep; nu = (pr / np.maximum(pr.sum(1, keepdims=True), 1e-300)).mean(0)
x = LR * H
phi_a = np.where(rep, (1 - (1 - x) ** np.maximum(a, 1)) / (np.maximum(a, 1) * x), 0)
phibar = phi_a.sum(0) / rep.sum(0)
m = nu * phibar
out = {"nu": nu.round(4).tolist(), "phibar": phibar.round(4).tolist()}
for ai in (0, 3):
    pred_h = m[ai] / m.sum()
    m1 = m.copy(); m1[ai] = nu[ai] * 1.0
    pred_1 = m1[ai] / m1.sum()
    res = {}
    for att in ("none", "step1"):
        r = ssim.run(DQWorld("X", S, WS, MVARS["inf"], h=H, D=1), "COVER", att, ai, lr0=LR, decay=1e12,
                     eta_s=0.1, beta=0.0, T=T, seed=WS + 1)
        res[att] = r["om"]
    out[f"S5_client{ai}"] = dict(pred_honest=round(pred_h, 4), pred_step1=round(pred_1, 4),
                                 meas_honest=res["none"], meas_step1=res["step1"])
for att, pred in (("fake3", 0.2 * 4 / 1.6), ("fakes1", 0.4), ("fakes3", 0.8)):
    r = ssim.run(DQWorld("X", S, WS, MVARS["inf"], h=H, D=1), "DC", att, 3, lr0=LR, decay=1e12,
                 eta_s=0.1, beta=0.0, T=T, seed=WS + 1)
    out[f"S8_{att}"] = dict(pred_exactDC=pred, meas_DC=r["om"])
eps = 1e-6; v = np.array([eps, .02, .05, .08, .1])
w = ssim.dq_w_cap(c["pi"][None, :, None], 0.0, v[None, :, None], np.ones((1, K, 1), bool))[0, 0, 0]
out["S2"] = dict(code=float(w), formula=1 / (1 + eps * (1 / v[1:]).sum()))
print(json.dumps(out, indent=1))
