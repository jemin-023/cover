"""GPT-2 saturation measurement (2026-11-22, exploratory, runs on Kaggle 2xT4): how large is eta*h*s for the real
local runs? This decides how big the step-heterogeneity (curvature) tilt T1 of 02_math/08 is on GPT-2.

World X (rho = 1), seed SEED, FFA sketch exactly as in fedlora.run. Two points:
  start  theta = 0                                    (round 0, local lr = lr0)
  mid    theta after MID_STEPS SGD steps on the pooled training data at lr0 (a stand-in for mid-training; label only)
For every client k and point:
  g        mean B-gradient on NB fixed minibatches of client k (fp32)
  h_g      g^T H g / |g|^2: curvature along the gradient, H = B-Hessian of F_k (HVP, fp32)
  lam_max  top Hessian eigenvalue by power iteration, for the groups all / lower (layers 0-9) / top (10-11)
  phi_emp  <-Delta, g>/(lr s_k |g|^2) after the client's own s_k-step local SGD run from theta, Delta = x_end - theta.
           phi = 1: no saturation (FedNova's 1/steps normalisation exact); for a quadratic along g it equals
           phi_s(lr h) = (1-(1-lr h)^s)/(s lr h) (08 T1). Compared with the prediction phi_s(lr h_g).
  h_sec    <Delta, g(theta+Delta) - g(theta)>/|Delta|^2 (secant curvature along the actual run)
Reports lr*h*s for lr = lr0 (round 0) and lr0/(1+20/20) (round 20). Output: JSON lines.
usage: python curvature.py OUT.jsonl CLIENTS(comma list) [SEED]
"""
import os
import sys
import json
import time
import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fedlora as fl  # noqa: E402

NB, POWER_IT, MID_STEPS = (int(x) for x in os.environ.get("CURV_CFG", "6,25,150").split(","))
LOW = fl.L - fl.TOP_K


def flat(ts):
    return torch.cat([t.reshape(-1) for t in ts])


def main(out, clients, seed):
    dev = "cuda"
    fed = fl.Fed(dev=dev, amp=False, compile_model=False)
    pools = fl.load_pools()
    train, test = fl.make_world(pools, fl.WORLDS["X"], seed)
    fed.set_sketch(train, np.random.default_rng([seed, 2]))
    lr0 = fl.CFG["lr0"]
    groups = {"all": range(fl.L), "lower": range(LOW), "top": range(LOW, fl.L)}

    def params(layers):
        return [b for l in layers for b in fed.B[l]]

    def loss_grad(theta, batches, layers, create=False):
        fed.set(theta)
        P = params(layers)
        for p in P:
            p.requires_grad_(True)
        tot = None
        for ids in batches:
            gs = torch.autograd.grad(fed.loss(ids) / fl.LOSS_SCALE, P, create_graph=create)
            tot = list(gs) if tot is None else [a + b for a, b in zip(tot, gs)]
        for p in P:
            p.requires_grad_(False)
        return P, [t / len(batches) for t in tot]

    def hvp(theta, batches, layers, v):
        fed.set(theta)
        P = params(layers)
        for p in P:
            p.requires_grad_(True)
        acc = None
        for ids in batches:
            gs = torch.autograd.grad(fed.loss(ids) / fl.LOSS_SCALE, P, create_graph=True)
            dot = sum((g * vv).sum() for g, vv in zip(gs, v))
            hv = torch.autograd.grad(dot, P)
            acc = list(hv) if acc is None else [a + b for a, b in zip(acc, hv)]
        for p in P:
            p.requires_grad_(False)
        return [a / len(batches) for a in acc]

    # mid point: SGD on the pooled training data (all layers)
    rng = np.random.default_rng([seed, 99])
    pooled = np.concatenate(train)
    theta_mid = fed.zeros()
    fed.set(theta_mid)
    P = params(range(fl.L))
    for p in P:
        p.requires_grad_(True)
    for _ in range(MID_STEPS):
        ids = fed.ids(pooled[rng.integers(0, len(pooled), fl.BATCH)])
        gs = torch.autograd.grad(fed.loss(ids) / fl.LOSS_SCALE, P)
        with torch.no_grad():
            for p, g in zip(P, gs):
                p.sub_(g, alpha=lr0)
    for p in P:
        p.requires_grad_(False)
    theta_mid = [[b.detach().clone() for b in fed.B[l]] for l in range(fl.L)]

    with open(out, "a") as f:
        for point, theta in (("start", fed.zeros()), ("mid", theta_mid)):
            for k in clients:
                t0 = time.time()
                krng = np.random.default_rng([seed, 50, k])
                data = train[k]
                batches = [fed.ids(data[krng.integers(0, len(data), fl.BATCH)]) for _ in range(NB)]
                rec = dict(point=point, client=k, seed=seed, steps=int(fl.TAU[k]), lr0=lr0)
                # gradient and curvature along it (all layers)
                _, g = loss_grad(theta, batches, range(fl.L))
                g = [x.detach() for x in g]
                gn2 = float(flat(g).pow(2).sum())
                Hg = hvp(theta, batches, range(fl.L), g)
                rec["h_g"] = float(flat(Hg) @ flat(g)) / gn2
                # power iteration per group
                for gname, layers in groups.items():
                    v = [torch.randn_like(b) for b in params(layers)]
                    nv = float(flat(v).norm()); v = [x / nv for x in v]
                    lam = 0.0
                    for _ in range(POWER_IT):
                        Hv = hvp(theta, batches, layers, v)
                        lam = float(flat(Hv) @ flat(v))
                        nh = float(flat(Hv).norm())
                        v = [x / max(nh, 1e-30) for x in Hv]
                    rec[f"lam_max_{gname}"] = lam
                # the client's own local run (all layers, as COVER's strong clients / full-depth weak steps)
                for tag, lr in (("r0", lr0), ("r20", lr0 / (1 + 20 / 20))):
                    s = int(fl.TAU[k])
                    rep, raw = fed.local(theta, data, s, 0, lr, np.random.default_rng([seed, 60, k]))
                    dlt = [d for l in range(fl.L) for d in raw[l]]
                    dflat = flat(dlt)
                    rec[f"phi_emp_{tag}"] = float(-(dflat @ flat(g))) / (lr * s * gn2)
                    x = lr * rec["h_g"]
                    rec[f"phi_pred_{tag}"] = (1 - (1 - x) ** s) / (s * x) if x > 0 else 1.0
                    th_end = [[theta[l][j] + raw[l][j] for j in range(3)] for l in range(fl.L)]
                    _, g2 = loss_grad(th_end, batches, range(fl.L))
                    rec[f"h_sec_{tag}"] = float(dflat @ (flat(g2) - flat(g))) / float(dflat @ dflat)
                    rec[f"lr_hg_s_{tag}"] = lr * rec["h_g"] * s
                    rec[f"lr_lammax_s_{tag}"] = lr * rec["lam_max_all"] * s
                rec["sec"] = round(time.time() - t0, 1)
                print(json.dumps(rec), flush=True)
                f.write(json.dumps(rec) + "\n"); f.flush()


if __name__ == "__main__":
    # the fused SDPA kernels have no double backward (HVPs need one): force the math attention backend
    from torch.nn.attention import sdpa_kernel, SDPBackend
    with sdpa_kernel(SDPBackend.MATH):
        main(sys.argv[1], [int(c) for c in sys.argv[2].split(",")], int(sys.argv[3]) if len(sys.argv) > 3 else 100)
