# Kaggle kernel: LM10 acceptance check of fedlora_inf.py (prereg code/results/lm/prereg_lm10.md, "Implementation" item 2),
# USED seeds only (100), T4 fp16, no compile, GPU0 only. Prints the md5s of the new files (filled into the prereg at launch).
# Output: check_inf.jsonl (one row per check, last row {"check": "all", "ok": true, "scope": "full"}).
import glob, hashlib, json, os, shutil, subprocess, sys
EXPECT = {"fedlora.py": "e5e4be071253ae2d732dcbc2b375e8f0", "fedlora_dc.py": "58f75c3274d1f036b9f8a2ad42fd00bc",
          "dc_arms.py": "047ac69c5048b6fe4c697c5f7d18bc07"}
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
for f in ("fedlora_inf.py", "check_inf.py"):
    print(f, "md5", hashlib.md5(open(W + "/code/lm/" + f, "rb").read()).hexdigest(), flush=True)
sh = lambda c: subprocess.run(c, shell=True)
sh("nvidia-smi --query-gpu=name,memory.total --format=csv")
sh("pip uninstall -y torchao >/dev/null 2>&1; pip install -q transformers==5.20.2 peft==0.21.2")
env = dict(os.environ, FEDLORA_AMP="fp16", FEDLORA_COMPILE="0", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True",
           CUDA_VISIBLE_DEVICES="0")
rc = subprocess.run([sys.executable, "code/lm/check_inf.py"], cwd=W, env=env).returncode
print("check_inf exit code", rc, flush=True)
shutil.copy(W + "/code/results/lm/check_inf.jsonl", "/kaggle/working/check_inf.jsonl")
sh("cut -c1-400 /kaggle/working/check_inf.jsonl")
