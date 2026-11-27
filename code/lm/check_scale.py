"""check_scale.py - acceptance checks of code/lm/fedlora_scale.py (CPU, laptop; run under tools/memguard.sh).

A. GPT-2: fedlora_dc.run_ref on fedlora_scale.ScaleFed("gpt2") reproduces run_ref on the frozen fedlora.Fed (same sketch A
   replayed into both, because the sketch SVD is not reproducible between calls) for COVER-clip, FedNova-clip and FedAvg-n:
   every number of the plain and PP2 rows, the step counts and the final theta. Tiny config: T = 2, step budgets 4/3/2/2/1,
   16 test blocks per client, 2 sketch blocks. Also ScaleFed's own sketch (not replayed) spans the same subspaces as fedlora's.
B. Llama-tiny (random 6-layer GQA Llama, no download; needs code/lm/data_llama): the 3-tensor block view (group/ungroup
   round trip, grouping-invariance of a run), the Llama A sketch (captures the top-r energy of the gradient's input space),
   macs_ratio reproduces FedLora's GPT-2 C_RATIO_MACS, every arm of the scale plan runs and is finite.
  tools/memguard.sh .venv-lm/bin/python code/lm/check_scale.py [--skip_b] [--tol 1e-6]
Rows go to code/results/lm/check_scale.jsonl (last row: check "all").
"""
import os
import sys
import json
import time
import argparse
import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fedlora as FL                                   # noqa: E402
import dc_arms as DC                                   # noqa: E402
import fedlora_dc as FD                                # noqa: E402
import fedlora_scale as FS                             # noqa: E402

KEYS = ["xent", "worst", "weak", "mixt", "acc", "worst_acc", "jitter"]
ROWS = []


def log(**r):
    ROWS.append(r)
    print(json.dumps(r), flush=True)


def tiny_harness():
    FL.TAU = np.array([4, 3, 2, 2, 1])
    FL.N_TEST, FL.N_SKETCH = 16, 2


def row_diff(a, b):
    """max abs difference over every numeric field of two result rows (plus step-count equality)."""
    d = {k: abs(a[k] - b[k]) for k in KEYS}
    for k in ("pc", "pacc", "base_pc", "base_acc"):
        d[k] = float(np.max(np.abs(np.subtract(a[k], b[k]))))
    d["hist"] = float(max(np.max(np.abs(np.subtract(x[1], y[1]))) for x, y in zip(a["hist"], b["hist"])))
    return max(d.values()), a["steps"] == b["steps"] and a["hist"][-1][0] == b["hist"][-1][0]


def check_a(tol, seed=100, T=2):
    tiny_harness()
    ref = FL.Fed(dev="cpu", amp=False, compile_model=False)
    new = FS.ScaleFed("gpt2", dev="cpu", amp=False)
    new.configure_harness()
    pools = FL.load_pools()
    train, _ = FL.make_world(pools, 1.0, seed)
    # the harness constants of ScaleFed("gpt2") are the frozen ones
    log(check="A.consts", ok=bool(FL.L == 12 and FL.LOWEST == [0, 0, 0, 10, 10] and new.c_ratio == FL.C_RATIO_MACS
                                  and new.top_k == FL.TOP_K and new.groups == [[0], [1], [2]]), c_ratio=new.c_ratio)
    # sketch: ScaleFed's own implementation vs fedlora.Fed's
    t0 = time.time()
    FD.fix_sketch(ref, train, seed)                       # runs fedlora.Fed.set_sketch once, then replays that A
    A0 = [[a.detach().clone() for a in ref.A[l]] for l in range(FL.L)]
    new.set_sketch(train, np.random.default_rng([seed, 2]))
    dproj = max(float(torch.linalg.norm(a1.T @ a1 - a2.T @ a2) / torch.linalg.norm(a1.T @ a1))
                for l in range(FL.L) for a1, a2 in zip(A0[l], new.A[l]))
    log(check="A.sketch_subspace", max_proj_rel_diff=dproj, ok=bool(dproj < 1e-3), secs=round(time.time() - t0, 1))
    new.load_A(A0)
    for arm, hp in (("COVER-clip", (1.0, 0.5)), ("FedNova-clip", (0.3, 0.5)), ("FedAvg-n", (1.0, 0.0))):
        t0 = time.time()
        r1 = FD.run_ref(ref, pools, "X", arm, seed, hp, T, FL.CFG["lr0"], FL.CFG["decay"], eval_every=1, keep_theta=True)
        r2 = FD.run_ref(new, pools, "X", arm, seed, hp, T, FL.CFG["lr0"], FL.CFG["decay"], eval_every=1, keep_theta=True)
        out = dict(check=f"A.{arm}", hp=list(hp), T=T, xent_ref=r1[0]["xent"], xent_scale=r2[0]["xent"],
                   xent_pp2_ref=r1[1]["xent"], xent_pp2_scale=r2[1]["xent"], steps=r1[0]["steps"])
        ok = True
        for i, nm in enumerate(("plain", "PP2")):
            d, same = row_diff(r1[i], r2[i])
            out[f"maxdiff_{nm}"], ok = d, ok and same and d <= tol
        th = FD.theta_rel(r1[0]["_theta"], r2[0]["_theta"])
        out.update(theta_rel=th, bitwise=bool(out["maxdiff_plain"] == 0 and out["maxdiff_PP2"] == 0 and th == 0),
                   ok=bool(ok and th <= tol), secs=round(time.time() - t0, 1))
        log(**out)
    return all(r["ok"] for r in ROWS)


def check_b(tol, seed=100, T=3):
    tiny_harness()
    new = FS.ScaleFed("llama-tiny", dev="cpu", amp=False)
    new.configure_harness()
    pools = FL.load_pools()
    L = new.L
    log(check="B.consts", L=L, adapters_per_layer=len(new.B[0]), groups=new.groups, top_k=new.top_k,
        lowest=FL.LOWEST[3], c_ratio=new.c_ratio, dl=FL.DATA.split("/")[-1], ok=bool(L == 6 and DC.L == 6))
    gp = FS.macs_ratio(12, 2, 768, 50257, 12 * 768 ** 2, 11 * 768)
    log(check="B.macs_ratio_gpt2", value=gp, frozen=FL.C_RATIO_MACS, ok=bool(abs(gp - FL.C_RATIO_MACS) < 1e-12))
    # block view round trip
    g = torch.Generator().manual_seed(0)
    rt = [[torch.randn(tuple(b.shape), generator=g) for b in new.B[l]] for l in range(L)]
    err = max(float((x - y).abs().max()) for l in range(L) for x, y in zip(rt[l], new.ungroup(l, new.group(l, rt[l]))))
    sh = [[tuple(v.shape) for v in new.zeros()[l]] for l in range(L)][0]
    log(check="B.group_roundtrip", err=err, block_shapes=sh, ok=bool(err == 0 and len(sh) == 3))
    # Llama sketch: A captures the top-r input-space energy of G
    train, _ = FL.make_world(pools, 1.0, seed)
    new.keep_G = True
    new.set_sketch(train, np.random.default_rng([seed, 2]))
    worst = 1.0
    for l in range(L):
        for a, G in zip(new.A[l], new.G_last[l]):
            M = G.T.double() @ G.double()                                  # input-space Gram (in, in)
            top = float(torch.linalg.eigvalsh(M)[-FS.R:].sum())
            got = float(torch.trace(a.double() @ M @ a.double().T))
            worst = min(worst, got / top)
    orth = max(float(torch.linalg.norm(a @ a.T - torch.eye(FS.R))) for l in range(L) for a in new.A[l])
    log(check="B.sketch_energy", min_captured_over_top_r=worst, max_orth_err=orth, ok=bool(worst > 1 - 1e-4 and orth < 1e-4))
    A0 = [[a.detach().clone() for a in new.A[l]] for l in range(L)]
    new.keep_G = False
    new.load_A(A0)
    hps = {"COVER-clip": (1.0, 0.5), "FedNova-clip": (0.3, 0.5), "FedAvg-n": (1.0, 0.0), "COVER-rtr2-r0-clip": (1.0, 0.5)}
    res = {}
    for arm, hp in hps.items():
        t0 = time.time()
        rows = FD.run_ref(new, pools, "X", arm, seed, hp, T, FL.CFG["lr0"], FL.CFG["decay"], eval_every=1, keep_theta=True)
        res[arm] = rows
        fin = bool(all(np.isfinite(r["xent"]) for r in rows))
        log(check=f"B.run.{arm}", xent=rows[0]["xent"], xent_pp2=rows[1]["xent"], base=float(np.mean(rows[0]["base_pc"])),
            steps=rows[0]["steps"], ok=fin, secs=round(time.time() - t0, 1))
    # grouping invariance: another 3-way split of the same layer must give the same trajectory
    save = new.groups
    new.groups = [[0], [1], [2, 3]]
    r2 = FD.run_ref(new, pools, "X", "COVER-clip", seed, hps["COVER-clip"], T, FL.CFG["lr0"], FL.CFG["decay"],
                    eval_every=1, keep_theta=True)
    new.groups = save
    d, same = row_diff(res["COVER-clip"][0], r2[0])
    flat = lambda th: [[np.concatenate([x.reshape(-1) for x in layer])] for layer in th]     # layer vector, adapter order
    th = FD.theta_rel(flat(res["COVER-clip"][0]["_theta"]), flat(r2[0]["_theta"]))
    log(check="B.grouping_invariance", groups=[save, [[0], [1], [2, 3]]], maxdiff=d, theta_rel=th, ok=bool(same and d <= tol and th <= tol))
    return all(r["ok"] for r in ROWS if r["check"].startswith("B."))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip_b", action="store_true")
    ap.add_argument("--skip_a", action="store_true")
    ap.add_argument("--tol", type=float, default=1e-6)
    args = ap.parse_args()
    FD.check_frozen()
    ok = True
    if not args.skip_a:
        ok &= check_a(args.tol)
    if not args.skip_b:
        ok &= check_b(args.tol)
    log(check="all", ok=bool(ok), tol=args.tol)
    os.makedirs(FL.RES, exist_ok=True)
    with open(os.path.join(FL.RES, "check_scale.jsonl"), "a") as f:
        for r in ROWS:
            f.write(json.dumps(r) + "\n")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
