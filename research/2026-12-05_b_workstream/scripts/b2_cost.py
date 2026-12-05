"""D5: measured cost per client and per run, from the LM10 rows (Q, QX; T4 fp16; seeds 190-209) and bench_cost.jsonl.
Per step: executed FLOPs and ms from bench_cost (Tesla T4, fp16 autocast = the LM10 setting, batch 8 x 128).
Per report: upload of LoRA-B blocks the client trained: full depth 1.475 MB, top-2 layers 0.246 MB (research/d4/cost_model.out).
Download per present client: full adapter 1.475 MB (assumption: the server broadcasts every block every round).
Run: py -3 -I b2_cost.py <repo root>"""
import json, glob, os, sys
import numpy as np
root = sys.argv[1]
bench = [json.loads(l) for l in open(os.path.join(root, "code/results/lm/bench_cost.jsonl"))]
b = [r for r in bench if r["precision"] == "fp16" and r["batch"] == 8 and r["seq"] == 128][0]
GF = {k: b[k]["flops"] / 1e9 for k in ("top", "full", "ckpt")}
MS = {k: b[k]["ms"] for k in ("top", "full", "ckpt")}
MEM = {k: b[k]["peak_mib"] for k in ("top", "full", "ckpt")}
UP = {"full": 1.475, "top": 0.246}
print("T4 fp16, batch 8x128: GFLOP/step", {k: round(v, 1) for k, v in GF.items()}, " ms/step", {k: round(v, 1) for k, v in MS.items()},
      " peak MiB above resident", {k: round(v) for k, v in MEM.items()}, " resident MiB", round(b["resident_mib"]))
rows = []
for f in sorted(glob.glob(os.path.join(root, "code/results/lm/lm10_w*.jsonl"))):
    rows += [json.loads(l) for l in open(f)]
rows = [r for r in rows if r.get("exclude") is None and not r["arm"].endswith("+PP2") and r.get("inf")]
for world in ("Q", "QX"):
    print(f"\n== world {world} (per client k = 0..4; mean over 20 seeds; whole run T = 40)")
    for arm in ("FedAvg-n", "FedNova-clip", "COVER-rtr2-r0-clip"):
        R = [r for r in rows if r["world"] == world and r["arm"] == arm]
        depth = ["full"] * 3 + (["full"] * 2 if arm.startswith("COVER") else ["top"] * 2)
        steps = np.array([r["steps"] for r in R], float)
        reps = np.array([[sum(e["s"][k] is not None for e in r["inf"]) for k in range(5)] for r in R], float)
        gfl = steps * np.array([GF[d] for d in depth]) / 1e3                     # TFLOP
        sec = steps * np.array([MS[d] for d in depth]) / 1e3                     # GPU-seconds of local training
        up = reps * np.array([UP[d] for d in depth])
        mem = [MEM[d] for d in depth]
        secs = np.array([r["secs"] for r in R]); tim = np.array([[r["timing"][k] for k in ("setup", "round", "eval")] for r in R])
        print(f"  {arm:20s} steps {np.round(steps.mean(0)).astype(int)}  reports {np.round(reps.mean(0), 1)}")
        print(f"  {'':20s} local compute TFLOP {np.round(gfl.mean(0), 1)} (total {gfl.sum(1).mean():.0f});"
              f" local GPU-s {np.round(sec.mean(0), 1)}; peak act. MiB {np.round(mem).astype(int)}")
        print(f"  {'':20s} upload MB {np.round(up.mean(0), 1)} (total {up.sum(1).mean():.1f}); per report {[UP[d] for d in depth]}")
        print(f"  {'':20s} measured run wall time on T4 {secs.mean():.0f} s (setup {tim[:,0].mean():.1f}, mean round {tim[:,1].mean():.2f}, eval {tim[:,2].mean():.1f} per eval?)")
print("\nWeak-device view (client 4, budget 2 top-only steps/round): COVER spends floor(0.7035*2+u) full-depth steps = same expected FLOPs;"
      "\n  per-round compute: top-only 2 x %.0f = %.0f GFLOP vs full 1.41 x %.0f = %.0f GFLOP; upload 6x larger (1.475 vs 0.246 MB)"
      % (GF["top"], 2 * GF["top"], GF["full"], 1.407 * GF["full"]))
