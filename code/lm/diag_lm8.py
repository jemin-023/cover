"""diag_lm8.py - LM8 stability diagnostic (exploratory): one GPT-2 run through fedlora_dc.run_ref with per-round
instrumentation, arithmetic unchanged (the logging local below repeats Fed.local's ops and RNG draws; only loss.item()
is added; the server wrapper only reads). Logged per round t:
  lr; per client k: steps, lowest layer, first/last-step train loss; per layer and client: report norm |y_k,l|,
  the clip cap (CLIP_KAPPA x median) and clip factor; per layer: |FedNova delta|, |buf|, |theta change| (the server
  update eta_s*buf), |theta|; (with --dense) per-client test loss after every even round and the last 4 marks.
The fedlora metric (mean of the evals after rounds 25/30/35/40) is recomputed from the dense history.
  python code/lm/diag_lm8.py --arm COVER-clip --world X --seed 148 --hp 1.0,0.5 --tag diag148
Output: code/results/lm/lm8dev/diag_<tag>.json
"""
import os
import sys
import json
import argparse
import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fedlora as FL                                   # noqa: E402
import fedlora_dc as FDC                               # noqa: E402
import dc_arms as DC                                   # noqa: E402

LOG = dict(rounds=[])
_cur = dict(clients=[])


def local_logged(self, theta, data, steps, lowest, lr, rng, ckpt=False):
    """Fed.local (no ckpt) op for op, plus loss.item() per step."""
    assert not ckpt
    self.set(theta)
    tr = [b for l in range(lowest, FL.L) for b in self.B[l]]
    for b in tr:
        b.requires_grad_(True)
    losses = []
    for _ in range(steps):
        idx = rng.integers(0, len(data), FL.BATCH)
        lo = self.loss(self.ids(data[idx]))
        gs = torch.autograd.grad(lo, tr)
        losses.append(float(lo.item()) / FL.LOSS_SCALE)
        with torch.no_grad():
            for b, g in zip(tr, gs):
                b.sub_(g, alpha=lr / FL.LOSS_SCALE)
    for b in tr:
        b.requires_grad_(False)
    raw = {l: [b.detach() - v for b, v in zip(self.B[l], theta[l])] for l in range(lowest, FL.L)}
    rep = {l: [-d / (lr * steps) for d in raw[l]] for l in raw}
    _cur["clients"].append(dict(steps=steps, low=lowest, loss_first=losses[0], loss_last=float(np.mean(losses[-3:])),
                                loss_max=float(np.max(losses))))
    return rep, raw


def nrm(ts):
    return float(sum(float((v.float() ** 2).sum()) for v in ts)) ** 0.5


_orig_server_round = DC.server_round


def server_round_logged(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=None):
    ks_all = list(reps.keys())
    for c, k in zip(_cur["clients"], ks_all):
        c["k"] = int(k)
    rec = dict(t=t, lr=lr, clients=_cur["clients"], layers=[])
    th0 = [[v.detach().clone() for v in th] for th in theta]
    pre = []
    for l in range(FL.L):
        ks = [k for k in reps if l in reps[k]]
        if not ks:
            pre.append(None)
            continue
        norms = [nrm(reps[k][l]) for k in ks]
        cap = FL.CLIP_KAPPA * float(np.median(norms))
        pre.append(dict(l=l, ks=[int(k) for k in ks], ynorm=norms, cap=cap,
                        clipf=[min(1.0, cap / max(n, 1e-30)) for n in norms]))
    out = _orig_server_round(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=raws)
    for l in range(FL.L):
        if pre[l] is None:
            continue
        d = pre[l]
        d["upd"] = nrm([a - b for a, b in zip(theta[l], th0[l])])
        d["buf"] = nrm(buf[l])
        d["theta"] = nrm(theta[l])
        rec["layers"].append(d)
    rec["upd_tot"] = float(np.sqrt(sum(d["upd"] ** 2 for d in rec["layers"])))
    rec["theta_tot"] = float(np.sqrt(sum(d["theta"] ** 2 for d in rec["layers"])))
    if arm.sg and arm.sg_diag:
        rec["sg"] = arm.sg_diag[-1]
    LOG["rounds"].append(rec)
    _cur["clients"] = []
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", default="COVER-clip")
    ap.add_argument("--world", default="X")
    ap.add_argument("--seed", type=int, default=148)
    ap.add_argument("--hp", default="1.0,0.5")
    ap.add_argument("--T", type=int, default=40)
    ap.add_argument("--dense", action="store_true", help="evaluate after every even round (changes nothing else)")
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    FDC.check_frozen()
    hp = tuple(float(x) for x in a.hp.split(","))
    pools = FL.load_pools()
    fed = FL.Fed()
    fed.local = local_logged.__get__(fed)
    DC.server_round = server_round_logged
    rows = FDC.run_ref(fed, pools, a.world, a.arm, a.seed, hp, a.T, FL.CFG["lr0"], FL.CFG["decay"],
                       eval_every=1 if a.dense else 5)
    p, q = rows
    hist = p.get("hist", [])
    std = [np.mean(c) for t, c in hist if t + 1 in (25, 30, 35, 40)]  # None under --dense (odd marks not evaluated)
    LOG.update(arm=a.arm, world=a.world, seed=a.seed, hp=list(hp), amp=os.environ.get("FEDLORA_AMP", "bf16"),
               xent_row=p["xent"], xent_std=float(np.mean(std)) if len(std) == 4 else None,
               hist=[(t, list(map(float, c))) for t, c in hist], pp2=q["xent"], ok=p.get("ok", True))
    d = os.path.join(FL.RES, "lm8dev")
    os.makedirs(d, exist_ok=True)
    json.dump(LOG, open(os.path.join(d, f"diag_{a.tag}.json"), "w"))
    print(f"{a.tag}: {a.world} {a.arm} seed {a.seed} hp {hp}: std metric {LOG['xent_std']} row {p['xent']:.4f} "
          f"PP2 {q['xent']:.4f}", flush=True)
    print(" curve " + " ".join(f"{t + 1}:{np.mean(c):.3f}" for t, c in hist), flush=True)


if __name__ == "__main__":
    main()
