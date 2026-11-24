"""run_fast.py - CLI for the batched engine (fedlora_fast.py). Result files have the fedlora.py format, so the existing
analysis scripts read them:  code/results/lm/<tag>_w<node><wid>.jsonl, one record per (world, arm, seed).

    python code/lm/run_fast.py --worlds X --arms COVER-clip FedNova-clip --seeds 80 81 82 83 --R 2 --tag lmf_check \\
        --tune_tag lm2t --node f

One batch = R seeds of ONE (world, arm) in lockstep (the engine needs a common `lowest` per client within a batch).
Resumable: (world, arm, seed, hp) keys already in <tag>_w*.jsonl are skipped. Same hp picking as fedlora.py
(`--tune_tag`, `--hp_arm`). Dtype from FEDLORA_AMP (bf16 default, fp16 on T4), exactly as fedlora.py.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fedlora as FL                       # noqa: E402
import fedlora_fast as FF                  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--worlds", nargs="+", default=["X"])
    ap.add_argument("--arms", nargs="+", default=["COVER-clip"])
    ap.add_argument("--seeds", nargs="+", type=int, required=True)
    ap.add_argument("--R", type=int, default=2, help="runs per batch (VRAM bound)")
    ap.add_argument("--T", type=int, default=FL.CFG["T"])
    ap.add_argument("--lr0", type=float, default=FL.CFG["lr0"])
    ap.add_argument("--decay", type=float, default=FL.CFG["decay"])
    ap.add_argument("--tag", required=True)
    ap.add_argument("--tune_tag", default="lm2t")
    ap.add_argument("--hp_arm", default=None)
    ap.add_argument("--sketch", choices=["all", "reach"], default="all")
    ap.add_argument("--node", default="f")
    ap.add_argument("--profile", action="store_true", help="print seconds per run and peak VRAM, then exit after one batch")
    args = ap.parse_args()

    os.makedirs(FL.RES, exist_ok=True)
    picks = FL.pick(args.tune_tag)
    pools = FL.load_pools()
    fed = FL.Fed(compile_model=False)      # only used for the sketch (same code path as the reference)
    eng = FF.Engine()
    done = FL.done_keys(args.tag)
    out = open(os.path.join(FL.RES, f"{args.tag}_w{args.node}0.jsonl"), "a")
    for w in args.worlds:
        for a in args.arms:
            hp = tuple(picks[f"{w}|{args.hp_arm or a}"])
            todo = [s for s in args.seeds if FL.key((w, a, s, hp)) not in done]
            for i in range(0, len(todo), args.R):
                seeds = todo[i: i + args.R]
                t0 = time.time()
                torch.cuda.reset_peak_memory_stats()
                rs = FF.run_batch(eng, fed, pools, w, a, seeds, hp, args.T, args.lr0, args.decay, sketch=args.sketch)
                for r in rs:
                    out.write(json.dumps(r) + "\n")
                out.flush()
                el = time.time() - t0
                print(f"{w} {a} seeds {seeds} hp {hp}: " + " ".join(f"{r['xent']:.4f}" for r in rs) +
                      f"  {el:.0f}s for {len(seeds)} runs = {el / len(seeds):.0f}s/run  peak {torch.cuda.max_memory_allocated() / 2**30:.2f} GB",
                      flush=True)
                if args.profile:
                    return


if __name__ == "__main__":
    main()
