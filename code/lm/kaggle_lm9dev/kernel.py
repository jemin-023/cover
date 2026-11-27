# Kaggle kernel: LM9 DEV (exploratory, USED seeds only; WORKLOG 2026-11-28), reference path of fedlora_dc.py, T4 fp16.
# Robust trust region dc_arms -rtr2[-r0] vs the LM8 arm COVER-tr2-clip, COVER-clip, FedNova-clip and naive FedAvg-n.
# Seeds: H 159 (LM8 fail), X 168 (LM8 fail), X 148 (LM7 bad), X 130, X 140 (normal). T = 40, tag lm9dev.
# GPU0 first runs code/lm/check_lm8.py (bitwise identity of the LM8 arms vs the LM8 dc_arms, T_equiv 5).
# Server steps: COVER arms at COVER-clip's LM2 pick (1.0, 0.5); FedNova-clip at its LM2 pick (lm2t); FedAvg-n (1.0, 0.0).
import glob, hashlib, os, shutil, subprocess, sys
EXPECT = {"fedlora.py": "e5e4be071253ae2d732dcbc2b375e8f0", "fedlora_dc.py": "58f75c3274d1f036b9f8a2ad42fd00bc",
          "dc_arms.py": "047ac69c5048b6fe4c697c5f7d18bc07", "dc_arms_lm8.py": "f4c54ddb154c86032bdf8fa5c32829fd"}
src = os.path.dirname(glob.glob("/kaggle/input/**/fedlora.py", recursive=True)[0])
W = "/kaggle/working/iitb"
os.makedirs(W + "/code/lm/data", exist_ok=True); os.makedirs(W + "/code/results/lm", exist_ok=True)
for f in os.listdir(src):
    dst = W + ("/code/lm/data" if f.endswith(".npy") else "/code/results/lm" if f.endswith(".jsonl") else "/code/lm")
    shutil.copy(os.path.join(src, f), os.path.join(dst, f))
for f, m in EXPECT.items():
    got = hashlib.md5(open(W + "/code/lm/" + f, "rb").read()).hexdigest()
    print(f, "md5", got, flush=True)
    assert got == m, f + " is not the expected version"
sh = lambda c: subprocess.run(c, shell=True)
sh("nvidia-smi --query-gpu=name,memory.total --format=csv")
sh("pip uninstall -y torchao >/dev/null 2>&1; pip install -q transformers==5.20.2 peft==0.21.2")
env = dict(os.environ, FEDLORA_AMP="fp16", FEDLORA_COMPILE="0", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True")
BASE = [sys.executable, "code/lm/fedlora_dc.py", "run", "--T", "40", "--tag", "lm9dev"]
SEEDS = [("H", 159), ("X", 168), ("X", 148), ("X", 130), ("X", 140)]
ARMS = ["COVER-rtr2-r0-clip", "COVER-rtr2-clip", "COVER-tr2-clip", "COVER-clip", "FedNova-clip", "FedAvg-n"]
jobs = []
for w, s in SEEDS:                      # bad seeds and new arms first, so a partial output is already informative
    for a in ARMS:
        if a == "FedAvg-n":
            hp = ["--stage", "tune", "--hps", "1.0,0.0"]
        elif a.startswith("COVER"):
            hp = ["--stage", "eval", "--tune_tag", "lm2t", "--hp_arm", "COVER-clip"]
        else:
            hp = ["--stage", "eval", "--tune_tag", "lm2t"]
        jobs.append(hp + ["--worlds", w, "--arms", a, "--seeds", str(s)])
per = {0: [[sys.executable, "code/lm/check_lm8.py", "code/lm/dc_arms_lm8.py", "5"]], 1: []}
for i, j in enumerate(jobs):
    g = i % 2
    per[g].append(BASE + ["--node", f"k{g}"] + j)

worker = ("import subprocess, sys, shutil, glob\nfor c in {cmds}:\n    print('RUN', c, flush=True)\n    for a in range(2):\n"
          "        if subprocess.run(c).returncode == 0: break\n"
          "    for f in glob.glob('code/results/lm/lm9dev_*.jsonl') + glob.glob('code/results/lm/lm8dev/check_lm8.jsonl'):"
          " shutil.copy(f, '/kaggle/working/')\n")
ps = [subprocess.Popen([sys.executable, "-c", worker.format(cmds=per[g])], cwd=W, env=dict(env, CUDA_VISIBLE_DEVICES=str(g)))
      for g in (0, 1)]
print("exit codes", [p.wait() for p in ps], flush=True)
for f in glob.glob(W + "/code/results/lm/lm9dev_*.jsonl") + glob.glob(W + "/code/results/lm/lm8dev/check_lm8.jsonl"):
    shutil.copy(f, "/kaggle/working/")
sh("wc -l /kaggle/working/*.jsonl")
