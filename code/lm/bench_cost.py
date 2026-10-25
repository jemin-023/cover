"""Measured cost of one local step on GPT-2 small (audit items D-cost, D-ckpt, D-memory, D-server).

The allocations in LM1 and C3 rest on cost models: the analytic MAC ratio top/full = 0.704 (fedlora.macs_per_token),
"checkpointing costs about one extra forward" (0.343 on the small net), and a rule-of-thumb activation memory
(1.4 GB vs 0.23 GB at seq 512, batch 4). This script measures them on the real PEFT model instead, for three step types:
  top    backprop through the top TOP_K layers only (what a weak device does in top-only FedNova)
  full   backprop through all 12 layers (COVER, FLOP-bound weak device)
  ckpt   full depth with activation checkpointing of every transformer block (COVER, memory-bound weak device)
Per step type: executed FLOPs (torch FlopCounterMode, which also counts the recomputed forward), peak activation
memory above the resident model (max_memory_allocated delta), and median wall clock. Plus the one-off FFA sketch
(dense base-weight gradient per client), which the overhead table counted as zero extra device gradients.
Token ids are random: cost does not depend on their values. No training result is touched.

Run from the project root: python code/lm/bench_cost.py [--shapes 8x128 4x512] [--reps 20]  (FEDLORA_AMP=fp16 on T4)
Appends one JSON line per (shape, precision) to code/results/lm/bench_cost.jsonl.
"""
import os
import sys
import json
import time
import argparse
import numpy as np
import torch
from torch.utils.flop_counter import FlopCounterMode

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fedlora as fl                                    # noqa: E402
from fedlora import set_checkpointing                   # noqa: E402


def step(fed, ids, lowest, lr=0.1):
    """One local SGD step on the B blocks of layers >= lowest, exactly as Fed.local does it."""
    tr = [b for l in range(lowest, fl.L) for b in fed.B[l]]
    for b in tr:
        b.requires_grad_(True)
    gs = torch.autograd.grad(fed.loss(ids), tr)
    with torch.no_grad():
        for b, g in zip(tr, gs):
            b.sub_(g, alpha=lr / fl.LOSS_SCALE)
    for b in tr:
        b.requires_grad_(False)


def sketch_grad(fed, ids):
    """One client's FFA sketch contribution: dense gradient of every adapted base weight (Fed.set_sketch)."""
    Ws = [w for l in range(fl.L) for w in fed.W[l]]
    for w in Ws:
        w.requires_grad_(True)
    torch.autograd.grad(fed.loss(ids), Ws)
    for w in Ws:
        w.requires_grad_(False)


def measure(fed, fn, reps):
    torch.cuda.synchronize()
    fn()                                                # warm-up (kernels, allocator)
    torch.cuda.synchronize()
    with FlopCounterMode(display=False) as fc:
        fn()
    flops = fc.get_total_flops()
    torch.cuda.synchronize()
    base = torch.cuda.memory_allocated()
    torch.cuda.reset_peak_memory_stats()
    fn()
    torch.cuda.synchronize()
    peak = torch.cuda.max_memory_allocated() - base
    ts = []
    for _ in range(reps):
        torch.cuda.synchronize()
        t = time.perf_counter()
        fn()
        torch.cuda.synchronize()
        ts.append(time.perf_counter() - t)
    return dict(flops=flops, peak_mib=peak / 2**20, ms=1e3 * float(np.median(ts)),
                ms_iqr=[1e3 * float(np.percentile(ts, 25)), 1e3 * float(np.percentile(ts, 75))])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shapes", nargs="+", default=["8x128", "4x512"], help="BATCHxSEQ; 8x128 is the LM1 setting")
    ap.add_argument("--reps", type=int, default=20)
    ap.add_argument("--fp32", action="store_true", help="also measure without autocast")
    args = ap.parse_args()
    fed = fl.Fed(compile_model=False)
    fed.set(fed.zeros())
    resident = torch.cuda.memory_allocated() / 2**20
    rng = np.random.default_rng(0)
    out_path = os.path.join(fl.RES, "bench_cost.jsonl")
    os.makedirs(fl.RES, exist_ok=True)
    for amp in ([True, False] if args.fp32 else [True]):
        fed.amp = amp
        prec = os.environ.get("FEDLORA_AMP", "bf16") if amp else "fp32"
        for shape in args.shapes:
            b, s = map(int, shape.split("x"))
            ids = torch.from_numpy(rng.integers(0, 50257, (b, s))).to(fed.dev)
            r = {}
            set_checkpointing(fed, False)
            r["top"] = measure(fed, lambda: step(fed, ids, fl.L - fl.TOP_K), args.reps)
            r["full"] = measure(fed, lambda: step(fed, ids, 0), args.reps)
            set_checkpointing(fed, True)
            r["ckpt"] = measure(fed, lambda: step(fed, ids, 0), args.reps)
            set_checkpointing(fed, False)
            sk = fl.N_SKETCH
            r["sketch"] = measure(fed, lambda: sketch_grad(fed, ids[:sk] if b >= sk else ids), max(3, args.reps // 4))
            ratio = {f"{a}/{c}_{m}": r[a][m] / r[c][m] for a, c in (("top", "full"), ("top", "ckpt"), ("full", "ckpt"))
                     for m in ("flops", "ms")}
            row = dict(gpu=torch.cuda.get_device_name(), torch=torch.__version__, precision=prec, batch=b, seq=s,
                       top_k=fl.TOP_K, resident_mib=resident, analytic_top_full=fl.C_RATIO_MACS, **r, ratios=ratio)
            with open(out_path, "a") as f:
                f.write(json.dumps(row) + "\n")
            print(f"\n{row['gpu']} {prec} batch {b} seq {s} (resident {resident:.0f} MiB)", flush=True)
            for k in ("top", "full", "ckpt", "sketch"):
                print(f"  {k:6s} {r[k]['flops'] / 1e9:8.1f} GFLOP  peak +{r[k]['peak_mib']:7.0f} MiB  "
                      f"{r[k]['ms']:7.1f} ms", flush=True)
            print("  " + "  ".join(f"{k} {v:.3f}" for k, v in ratio.items()), flush=True)
            print(f"  analytic MAC top/full {fl.C_RATIO_MACS:.3f}", flush=True)


if __name__ == "__main__":
    main()
