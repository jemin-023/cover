# Kaggle kernel: LM7 CONFIRMATORY (prereg code/results/lm/prereg_lm7.md), reference path of fedlora_dc.py, T4 fp16, no compile.
# One arm per GPU, worlds in order; --stage eval --tune_tag lm2t (LM2 picks); seeds 130-149; tag lm7.
import glob, hashlib, os, shutil, subprocess, sys
EXPECT = {"fedlora.py": "e5e4be071253ae2d732dcbc2b375e8f0", "fedlora_dc.py": "733b23d3f067e4db72d9a21824e15d49",
          "dc_arms.py": "862fbd038f49470c27522e8e268ea74f"}
WORLDS = ["X", "H"]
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
SEEDS = [str(s) for s in range(130, 150)]
def cmds(arm, g):
    return [[sys.executable, "code/lm/fedlora_dc.py", "run", "--stage", "eval", "--tune_tag", "lm2t", "--T", "40",
             "--tag", "lm7", "--node", f"k{g}", "--worlds", w, "--arms", arm, "--seeds"] + SEEDS for w in WORLDS]
worker = ("import subprocess, sys, shutil, glob\nfor c in {cmds}:\n    print('RUN', c, flush=True)\n    for a in range(2):\n"
          "        if subprocess.run(c).returncode == 0: break\n"
          "    for f in glob.glob('code/results/lm/lm7_*.jsonl'): shutil.copy(f, '/kaggle/working/')\n")
ps = [subprocess.Popen([sys.executable, "-c", worker.format(cmds=cmds(arm, g))], cwd=W,
                       env=dict(env, CUDA_VISIBLE_DEVICES=str(g))) for g, arm in ((0, "COVER-clip"), (1, "FedNova-clip"))]
print("exit codes", [p.wait() for p in ps], flush=True)
for f in glob.glob(W + "/code/results/lm/lm7_*.jsonl"):
    shutil.copy(f, "/kaggle/working/")
sh("wc -l /kaggle/working/lm7_*.jsonl")
