# Kaggle kernel: DC dev pilot (NOT confirmatory; tuning seeds 100-102), Kaggle share = worlds X (GPU0) and S1 (GPU1),
# T4 fp16, no compile, batched engine path of code/lm/fedlora_dc.py (--engine fast) at R = RUNS_PER_BATCH.
# Same grid as code/lm/run_dcpilot_d1.sh (d1 runs world H on the reference path).
import glob, hashlib, os, shutil, subprocess, sys
EXPECT = "e5e4be071253ae2d732dcbc2b375e8f0"
ENGINE, RUNS_PER_BATCH = "fast", "__R__"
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
S = ["--seeds", "100", "101", "102"]
def cmds(world, g):
    P = [sys.executable, "code/lm/fedlora_dc.py", "run", "--stage", "tune", "--T", "40", "--tag", "dcp",
         "--node", f"k{g}", "--worlds", world, "--engine", ENGINE, "--R", RUNS_PER_BATCH] + S
    return [P + ["--arms", "COVER-clip", "EBDFC-k0.4-clip", "EBDFC-k0.4-s0.5-clip", "EBDFC-k0.4-dq-tz-clip",
                 "--hps", "1.0,0.5", "1.0,0.0"],
            P + ["--arms", "FedNova-clip", "EBDFC-k0.4-s0.25-clip", "EBDFC-k1.6-clip", "--hps", "1.0,0.5"]]
worker = "import subprocess, sys\nfor c in {cmds}:\n    print('RUN', c, flush=True)\n    for a in range(2):\n        if subprocess.run(c).returncode == 0: break\n"
ps = [subprocess.Popen([sys.executable, "-c", worker.format(cmds=cmds(w, g))], cwd=W,
                       env=dict(env, CUDA_VISIBLE_DEVICES=str(g))) for g, w in ((0, "X"), (1, "S1"))]
print("exit codes", [p.wait() for p in ps], flush=True)
for f in glob.glob(W + "/code/results/lm/dcp_*.jsonl"):
    shutil.copy(f, "/kaggle/working/")
sh("wc -l /kaggle/working/dcp_*.jsonl")
