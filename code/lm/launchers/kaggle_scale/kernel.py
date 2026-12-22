# Kaggle kernel: SCALE CHECK of COVER on TinyLlama-1.1B (EXPLORATORY, tuning seeds 100-102 already used; WORKLOG 2026-11-28).
# code/lm/fedlora_scale.py (model-agnostic runner over fedlora_dc.run_ref), PEFT LoRA r=8 on q,k,v,o of all 22 layers,
# FFA-LoRA, world X, arms FedAvg-n / FedNova-clip / COVER-clip / COVER-rtr2-r0-clip, T4 fp16 (autocast, loss scale 1024).
# Server steps are GPT-2's tuned values (X): COVER arms (1.0, 0.5), FedNova-clip (0.3, 0.5), FedAvg-n (1.0, 0.0) -
# UNTUNED for TinyLlama. One process per GPU (model loaded once), jobs interleaved over the 2 GPUs.
# 1. timed smoke (T=2, COVER-clip, GPU0). 2. LOCAL-LR PILOT (the GPT-2 lr0 = 0.2 DIVERGES on TinyLlama: the T=2 smoke of
# 2026-11-28 went from base F_pi 2.35 to 11.06, results/lm/scalesmoke_lr0.2_k.jsonl): world X, seed 100, T = 20, COVER-clip
# (1.0,0.5) and FedNova-clip (0.3,0.5), lr0 grid below over the 2 GPUs; lr0 = the grid value with the lowest mean F_pi of the
# two arms that improves on the base for both (else the smallest). 3. the plan, cut automatically if the estimate exceeds the
# remaining budget: 3 seeds T=40 -> 2 seeds T=40 -> 2 seeds T=30 -> 1 seed T=30. Prints "PILOT ..." and "PLAN ..." lines.
import glob, hashlib, json, os, shutil, subprocess, sys, time
EXPECT = {"fedlora.py": "e5e4be071253ae2d732dcbc2b375e8f0", "fedlora_dc.py": "58f75c3274d1f036b9f8a2ad42fd00bc",
          "dc_arms.py": "047ac69c5048b6fe4c697c5f7d18bc07", "fedlora_scale.py": "fb73d2d2a75ef9a8a24ac03a80cd8bcb"}
BUDGET_H = 9.0
T0 = time.time()
LR_GRID = [0.05, 0.02, 0.01, 0.005, 0.002]
PILOT_ARMS = [("COVER-clip", "1.0,0.5"), ("FedNova-clip", "0.3,0.5")]
HF = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
SEEDS = [100, 101, 102]
ARMS = ["COVER-clip", "FedNova-clip", "COVER-rtr2-r0-clip", "FedAvg-n"]
HP = ["COVER-clip=1.0,0.5", "FedNova-clip=0.3,0.5", "COVER-rtr2-r0-clip=1.0,0.5", "FedAvg-n=1.0,0.0"]
src = os.path.dirname(glob.glob("/kaggle/input/**/fedlora_scale.py", recursive=True)[0])
W = "/kaggle/working/iitb"
os.makedirs(W + "/code/lm/data_llama", exist_ok=True); os.makedirs(W + "/code/results/lm", exist_ok=True)
for f in os.listdir(src):
    if f.startswith("dl_") and f.endswith(".npy"):
        shutil.copy(os.path.join(src, f), W + "/code/lm/data_llama/" + f[3:])
    elif f.endswith(".py"):
        shutil.copy(os.path.join(src, f), W + "/code/lm/" + f)
for f, m in EXPECT.items():
    got = hashlib.md5(open(W + "/code/lm/" + f, "rb").read()).hexdigest()
    print(f, "md5", got, flush=True)
    assert got == m, f + " is not the expected version"
sh = lambda c: subprocess.run(c, shell=True)
sh("nvidia-smi --query-gpu=name,memory.total --format=csv")
sh("pip uninstall -y torchao >/dev/null 2>&1; pip install -q transformers==5.20.2 peft==0.21.2")
sh(f"{sys.executable} -c \"from huggingface_hub import snapshot_download as s; "
   f"print(s('{HF}', allow_patterns=['*.json','*.safetensors','tokenizer.model']))\"")      # one download, before the workers
env = dict(os.environ, FEDLORA_AMP="fp16", FEDLORA_COMPILE="0", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True")
RUN = [sys.executable, "code/lm/fedlora_scale.py", "run", "--model", "tinyllama", "--hf", HF, "--worlds", "X"]


def smoke(extra):
    tag = "scalesmoke" + ("32" if extra else "16")
    r = subprocess.run(RUN + ["--arms", "COVER-clip", "--seeds", "100", "--T", "2", "--eval_every", "1", "--tag", tag,
                              "--hp", HP[0], "--lr0", "0.005"] + extra, cwd=W, env=dict(env, CUDA_VISIBLE_DEVICES="0"))
    rows = [json.loads(l) for f in glob.glob(f"{W}/code/results/lm/{tag}_w*.jsonl") for l in open(f)]
    plain = [x for x in rows if x.get("deploy") == "plain"]
    if r.returncode != 0 or not plain or not plain[0].get("timing") or not all(map(lambda v: v == v and v < 1e9, [plain[0]["xent"]])):
        return None
    return plain[0]


mode, s = "fp16", smoke([])
if s is None:
    print("SMOKE fp16 FAILED (nan/inf/OOM): retrying in fp32 without autocast", flush=True)
    mode, s = "fp32", smoke(["--no_amp"])
assert s is not None, "smoke failed in fp16 and fp32"
tm = s["timing"]
print(f"SMOKE {mode}: xent {s['xent']:.4f} base {sum(s['base_pc']) / 5:.4f} setup {tm['setup']:.1f}s round {tm['round']:.2f}s "
      f"eval {tm['eval']:.1f}s steps {s['steps']}", flush=True)


def pilot():
    """lr0 pilot; returns the chosen lr0 (see header)."""
    jobs = [(lr, a, hp) for lr in LR_GRID for a, hp in PILOT_ARMS]
    pro = []
    for g in (0, 1):
        cmds = [RUN + ["--arms", a, "--seeds", "100", "--T", "20", "--lr0", str(lr), "--tag", f"scalepilot{lr}", "--hp",
                       f"{a}={hp}"] + (["--no_amp"] if mode == "fp32" else []) for (lr, a, hp) in jobs[g::2]]
        code = "import subprocess,sys\nfor c in %r:\n    subprocess.run(c)\n" % cmds
        pro.append(subprocess.Popen([sys.executable, "-c", code], cwd=W, env=dict(env, CUDA_VISIBLE_DEVICES=str(g))))
    for p in pro:
        p.wait()
    res = {}
    for lr in LR_GRID:                                    # failed (non-finite) rows carry no lr0, so key by the per-lr tag
        for f in glob.glob(W + f"/code/results/lm/scalepilot{lr}_w*.jsonl"):
            shutil.copy(f, "/kaggle/working/")
            for l in open(f):
                r = json.loads(l)
                if r.get("deploy") == "plain":
                    res[(lr, r["arm"])] = r
    best = None
    for lr in LR_GRID:
        rs = [res.get((lr, a)) for a, _ in PILOT_ARMS]
        ok = all(r is not None and r.get("xent", 1e9) < 1e9 and r["xent"] < sum(r["base_pc"]) / 5 for r in rs)
        print("PILOT lr0 %g: " % lr + "  ".join("%s %s" % (a, ("%.4f" % r["xent"]) if r is not None and "xent" in r else "n/a")
              for (a, _), r in zip(PILOT_ARMS, rs)) + "  base " +
              ("%.4f" % (sum(rs[0]["base_pc"]) / 5) if rs[0] and rs[0].get("base_pc") else "n/a") + ("  ok" if ok else "  DIVERGED/NO GAIN"),
              flush=True)
        if ok:
            sc = sum(r["xent"] for r in rs) / len(rs)
            if best is None or sc < best[1]:
                best = (lr, sc)
    lr = best[0] if best else min(LR_GRID)
    print("PILOT chosen lr0 %g%s" % (lr, "" if best else "  (NO grid value improved on the base: smallest taken)"), flush=True)
    return lr


LR0 = pilot()
spent_h = (time.time() - T0) / 3600
print(f"elapsed before the main runs: {spent_h:.2f} h", flush=True)


def est_hours(n_seeds, T):          # per run: setup + T rounds + (baseline + 6 plain + 4 PP2 evals at T=40; 5 + 3 + 4 at T=30)
    n_eval = 11 if T == 40 else 8
    run = tm["setup"] + T * tm["round"] * 1.3 + n_eval * tm["eval"]       # x1.3: T=2 smoke round times are noisy
    return -(-n_seeds * len(ARMS) // 2) * run / 3600


for n_seeds, T in ((3, 40), (2, 40), (2, 30), (1, 30)):
    h = est_hours(n_seeds, T)
    print(f"PLAN candidate seeds {SEEDS[:n_seeds]} T {T}: estimated {h:.1f} h", flush=True)
    if h <= BUDGET_H - spent_h:
        break
print(f"PLAN chosen: seeds {SEEDS[:n_seeds]} T {T} ({mode}); estimated {h:.1f} h (budget {BUDGET_H} h, {spent_h:.1f} h spent), lr0 {LR0}", flush=True)
extra = [] if mode == "fp16" else ["--no_amp"]
cmd = RUN + ["--arms"] + ARMS + ["--seeds"] + [str(x) for x in SEEDS[:n_seeds]] + ["--T", str(T), "--lr0", str(LR0), "--tag", "scaleX",
                                                                                        "--hp"] + HP + extra
# jobs are (world, arm, seed) with arm outer; fedlora_scale splits them i % workers, so each GPU gets whole arms x seeds
ps = [subprocess.Popen(cmd + ["--workers", "2", "--worker", str(g), "--node", f"k{g}"], cwd=W,
                       env=dict(env, CUDA_VISIBLE_DEVICES=str(g))) for g in (0, 1)]
copy = lambda: [shutil.copy(f, "/kaggle/working/") for f in glob.glob(W + "/code/results/lm/scale*.jsonl")]
while any(p.poll() is None for p in ps):
    time.sleep(120)
    copy()
codes = [p.returncode for p in ps]
print("exit codes", codes, flush=True)
if any(codes):                                       # one retry of a crashed worker (resumable: done runs are skipped)
    ps = [subprocess.Popen(cmd + ["--workers", "2", "--worker", str(g), "--node", f"k{g}"], cwd=W,
                           env=dict(env, CUDA_VISIBLE_DEVICES=str(g))) for g, c in enumerate(codes) if c]
    print("retry exit codes", [p.wait() for p in ps], flush=True)
copy()
sh("wc -l /kaggle/working/*.jsonl")
