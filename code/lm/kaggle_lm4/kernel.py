# Kaggle kernel for LM4-H seeds 90-99 (ADDENDUM 1 of code/results/lm/prereg_lm4_lm5.md). 2 x T4, fp16, no compile.
# One worker per GPU; each worker runs whole seed pairs (COVER-clip then FedNova-clip) so a pair never splits.
import glob, hashlib, os, shutil, subprocess, sys
EXPECT = "e5e4be071253ae2d732dcbc2b375e8f0"
src = os.path.dirname(glob.glob("/kaggle/input/**/fedlora.py", recursive=True)[0])
W = "/kaggle/working/iitb"
os.makedirs(W + "/code/lm/data", exist_ok=True); os.makedirs(W + "/code/results/lm", exist_ok=True)
for f in os.listdir(src):
    dst = W + ("/code/lm/data" if f.endswith(".npy") else "/code/results/lm" if f.endswith(".jsonl") else "/code/lm")
    shutil.copy(os.path.join(src, f), os.path.join(dst, f))
md5 = hashlib.md5(open(W + "/code/lm/fedlora.py", "rb").read()).hexdigest()
print("fedlora.py md5", md5, flush=True)
assert md5 == EXPECT, "fedlora.py is not the frozen version"
sh = lambda c: subprocess.run(c, shell=True)
sh("nvidia-smi --query-gpu=name,memory.total --format=csv; python -c 'import torch;print(torch.__version__)'")
sh("pip uninstall -y torchao >/dev/null 2>&1; pip install -q transformers==5.20.2 peft==0.21.2")
env = dict(os.environ, FEDLORA_AMP="fp16", FEDLORA_COMPILE="0", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True")
GPU_SEEDS = {0: [90, 92, 94, 96, 98], 1: [91, 93, 95, 97, 99]}
worker = """
import subprocess, sys
for sd in {seeds}:
    for attempt in range(3):
        r = subprocess.run([sys.executable, "code/lm/fedlora.py", "run", "--stage", "eval", "--arms", "COVER-clip",
            "FedNova-clip", "--worlds", "H", "--seeds", str(sd), "--tag", "lm4", "--tune_tag", "lm2t", "--node", "k{g}"])
        if r.returncode == 0: break
        print("FAILED seed", sd, "attempt", attempt, flush=True)
"""
ps = [subprocess.Popen([sys.executable, "-c", worker.format(seeds=GPU_SEEDS[g], g=g)], cwd=W,
                       env=dict(env, CUDA_VISIBLE_DEVICES=str(g))) for g in (0, 1)]
print("exit codes", [p.wait() for p in ps], flush=True)
for f in glob.glob(W + "/code/results/lm/lm4_*.jsonl"):
    shutil.copy(f, "/kaggle/working/")
sh("wc -l /kaggle/working/lm4_*.jsonl")
