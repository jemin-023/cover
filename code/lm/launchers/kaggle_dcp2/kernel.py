# Kaggle kernel: DC dev pilot (NOT confirmatory; tuning seeds 100-102), REFERENCE path of code/lm/fedlora_dc.py
# (one run at a time on the frozen fedlora.py), T4 fp16 autocast, no compile. One world list per GPU.
# Kernel iitb-dcp: X (GPU0), S1 (GPU1).  Kernel iitb-dcp2 (code/lm/kaggle_dcp2): H (GPU0), Q + L (GPU1).
# Grid for X/S1/H is the one in code/lm/run_dcpilot_d1.sh (33 runs per world).
import glob, hashlib, os, shutil, subprocess, sys
EXPECT = {"fedlora.py": "e5e4be071253ae2d732dcbc2b375e8f0", "fedlora_dc.py": "59171c208c456f029ee9add519be388b",
          "dc_arms.py": "b139a584f1bb391109ddf3a48ab455b7"}
PLAN = {0: ["H"], 1: ["Q", "L"]}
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
sh("nvidia-smi --query-gpu=name,memory.total --format=csv; python -c 'import torch;print(torch.__version__)'")
sh("pip uninstall -y torchao >/dev/null 2>&1; pip install -q transformers==5.20.2 peft==0.21.2")
env = dict(os.environ, FEDLORA_AMP="fp16", FEDLORA_COMPILE="0", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True")
S = ["--seeds", "100", "101", "102"]
def cmds(world, g):
    P = [sys.executable, "code/lm/fedlora_dc.py", "run", "--stage", "tune", "--T", "40", "--tag", "dcp",
         "--node", f"k{g}", "--worlds", world] + S
    if world in ("Q", "L"):      # smaller grid: references + COVER+DC at full and half strength + COVER+DC+DQ
        return [P + ["--arms", "COVER-clip", "FedNova-clip", "EBDFC-k0.4-clip", "EBDFC-k0.4-s0.5-clip",
                     "EBDFC-k0.4-dq-tz-clip", "--hps", "1.0,0.5"],
                P + ["--arms", "FedAvg-n", "--hps", "1.0,0.0"]]
    return [P + ["--arms", "COVER-clip", "EBDFC-k0.4-clip", "EBDFC-k0.4-s0.5-clip", "EBDFC-k0.4-dq-tz-clip",
                 "--hps", "1.0,0.5", "1.0,0.0"],
            P + ["--arms", "FedNova-clip", "EBDFC-k0.4-s0.25-clip", "EBDFC-k1.6-clip", "--hps", "1.0,0.5"]]
worker = ("import subprocess, sys, shutil, glob\nfor c in {cmds}:\n    print('RUN', c, flush=True)\n    for a in range(2):\n"
          "        if subprocess.run(c).returncode == 0: break\n"
          "    for f in glob.glob('code/results/lm/dcp_*.jsonl'): shutil.copy(f, '/kaggle/working/')\n")
ps = [subprocess.Popen([sys.executable, "-c", worker.format(cmds=[c for w in ws for c in cmds(w, g)])], cwd=W,
                       env=dict(env, CUDA_VISIBLE_DEVICES=str(g))) for g, ws in PLAN.items()]
print("exit codes", [p.wait() for p in ps], flush=True)
for f in glob.glob(W + "/code/results/lm/dcp_*.jsonl"):
    shutil.copy(f, "/kaggle/working/")
sh("wc -l /kaggle/working/dcp_*.jsonl")
