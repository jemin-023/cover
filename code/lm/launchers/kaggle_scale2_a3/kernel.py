# Kaggle kernel: SCALE2, preregistered second-model check of COVER on TinyLlama-1.1B (prereg code/results/lm/prereg_scale2.md).
# Same runner and settings the exploratory scale check (pandeyysurabhi/iitb-lm-scale, 28 Nov) ended on: fedlora_scale.py,
# PEFT LoRA r=8 on q,k,v,o, FFA-LoRA, world X, fp32 (the fp16 smoke failed there), lr0 0.002, T = 30, GPT-2's X server steps.
# Arms: COVER-rtr2-r0-clip (1.0,0.5), FedNova-clip (0.3,0.5), FedAvg-n (1.0,0.0). COVER-clip dropped (diverged at every lr0).
# Fresh seeds 210-215: GPU0 210-212, GPU1 213-215; seed-outer order so finished triples accumulate; a run is not started
# if it cannot finish before the 12 h limit.
import glob, hashlib, os, shutil, subprocess, sys, time
EXPECT = {"fedlora.py": "e5e4be071253ae2d732dcbc2b375e8f0", "fedlora_dc.py": "58f75c3274d1f036b9f8a2ad42fd00bc",
          "dc_arms.py": "047ac69c5048b6fe4c697c5f7d18bc07", "fedlora_scale.py": "fb73d2d2a75ef9a8a24ac03a80cd8bcb"}
T0 = time.time()
HF = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
ARMS = [("COVER-rtr2-r0-clip", "1.0,0.5"), ("FedNova-clip", "0.3,0.5"), ("FedAvg-n", "1.0,0.0")]
SEEDS = {0: [210, 211, 212], 1: [213, 214, 215]}
LIMIT_S = 11.6 * 3600       # stop starting runs past this point minus one run
RUN_S = 4000                # measured 3640-3860 s per run (T=30, fp32, T4) on 28 Nov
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
   f"print(s('{HF}', allow_patterns=['*.json','*.safetensors','tokenizer.model']))\"")
env = dict(os.environ, FEDLORA_COMPILE="0", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True")
RUN = [sys.executable, "code/lm/fedlora_scale.py", "run", "--model", "tinyllama", "--hf", HF, "--worlds", "X",
       "--T", "30", "--lr0", "0.002", "--tag", "scale2X", "--no_amp"]


def cmds(g):
    return [RUN + ["--arms", a, "--seeds", str(s), "--hp", f"{a}={hp}", "--node", f"s{g}"] for s in SEEDS[g] for a, hp in ARMS]


worker = ("import subprocess, sys, shutil, glob, time\nT0 = {t0}\nfor c in {cmds}:\n"
          "    if time.time() - T0 > {lim} - {run}:\n        print('SKIP (time)', c, flush=True); continue\n"
          "    print('RUN', c, flush=True)\n    for a in range(2):\n"
          "        if subprocess.run(c).returncode == 0: break\n"
          "    for f in glob.glob('code/results/lm/scale2X_*.jsonl'): shutil.copy(f, '/kaggle/working/')\n")
ps = [subprocess.Popen([sys.executable, "-c", worker.format(t0=T0, cmds=cmds(g), lim=LIMIT_S, run=RUN_S)], cwd=W,
                       env=dict(env, CUDA_VISIBLE_DEVICES=str(g))) for g in (0, 1)]
print("exit codes", [p.wait() for p in ps], flush=True)
for f in glob.glob(W + "/code/results/lm/scale2X_*.jsonl"):
    shutil.copy(f, "/kaggle/working/")
sh("wc -l /kaggle/working/scale2X_*.jsonl")
