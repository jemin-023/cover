# Kaggle kernel: DR1 dropout test run (research/2026-12-09_dropout/prereg_dr1.md, frozen before any DR1 row).
# fedlora_dropout.py on the unchanged reference path (fedlora.py / fedlora_dc.py / dc_arms.py), T4 fp16, no compile.
# GPU0 first runs the acceptance gate `fedlora_dropout.py check --run` (used seed 100); no DR1 seed runs if it fails.
# World X, scenarios X, X~CH, X~DM, X~S8, X~D0, X~RJ; arms SAFE2 (1.0,0.5), FedNova-clip (0.3,0.5), FedAvg-n (1.0,0.0),
# SAFE2~pm (1.0,0.5). Seeds 600-603: GPU0 600 602, GPU1 601 603. Rows go straight to /kaggle/working/res.
import glob, hashlib, json, os, shutil, subprocess, sys
EXPECT = {"fedlora.py": "e5e4be071253ae2d732dcbc2b375e8f0", "fedlora_dc.py": "58f75c3274d1f036b9f8a2ad42fd00bc",
          "dc_arms.py": "047ac69c5048b6fe4c697c5f7d18bc07", "fedlora_dropout.py": "087aa6b164098beee735a9c7d7a2b412"}
src = os.path.dirname(glob.glob("/kaggle/input/**/fedlora_dropout.py", recursive=True)[0])
W, OUT = "/kaggle/working/iitb", "/kaggle/working/res"
os.makedirs(W + "/code/lm/data", exist_ok=True); os.makedirs(W + "/code/results", exist_ok=True); os.makedirs(OUT, exist_ok=True)
if not os.path.exists(W + "/code/results/lm"):
    os.symlink(OUT, W + "/code/results/lm")
for f in os.listdir(src):
    if f.endswith(".npy"):
        shutil.copy(os.path.join(src, f), W + "/code/lm/data/" + f)
    elif f.endswith(".py"):
        shutil.copy(os.path.join(src, f), W + "/code/lm/" + f)
for f, m in EXPECT.items():
    got = hashlib.md5(open(W + "/code/lm/" + f, "rb").read()).hexdigest()
    print(f, "md5", got, flush=True)
    assert got == m, f + " is not the expected version"
assert len(glob.glob(W + "/code/lm/data/*.npy")) == 10, "data files missing"
sh = lambda c: subprocess.run(c, shell=True)
sh("nvidia-smi --query-gpu=name,memory.total --format=csv")
sh("pip uninstall -y torchao >/dev/null 2>&1; pip install -q transformers==5.20.2 peft==0.21.2")
env = dict(os.environ, FEDLORA_AMP="fp16", FEDLORA_COMPILE="0", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True")
rc = subprocess.run([sys.executable, "code/lm/fedlora_dropout.py", "check", "--run", "--check_seed", "100"], cwd=W,
                    env=dict(env, CUDA_VISIBLE_DEVICES="0")).returncode
last = json.loads(open(OUT + "/check_dropout.jsonl").read().strip().splitlines()[-1])
print("check exit", rc, "last row", last, flush=True)
assert rc == 0 and last.get("check") == "all" and last.get("ok") is True, "acceptance gate failed: no DR1 seed is run"

worker = ("import subprocess, sys\nc = {cmd}\nfor a in range(3):\n    print('RUN attempt', a, c, flush=True)\n"
          "    if subprocess.run(c).returncode == 0: break\n")
BASE = [sys.executable, "code/lm/fedlora_dropout.py", "run", "--plan", "dr1", "--tag", "dr1", "--T", "40"]
ps = [subprocess.Popen([sys.executable, "-c", worker.format(cmd=BASE + ["--node", f"k{g}", "--seeds"] + [str(s) for s in sds])],
                       cwd=W, env=dict(env, CUDA_VISIBLE_DEVICES=str(g)))
      for g, sds in ((0, (600, 602)), (1, (601, 603)))]
print("exit codes", [p.wait() for p in ps], flush=True)
sh("wc -l /kaggle/working/res/*.jsonl")
