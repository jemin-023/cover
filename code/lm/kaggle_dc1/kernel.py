# Kaggle kernel DC phase 1 (dev only, tuning seeds 100-102): GPU0 = engine profile per R (fp16, no compile) + one
# reference timing run; GPU1 = engine-vs-reference check of the new arms with a shared sketch A (code/lm/fedlora_dc.py).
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
P = [sys.executable, "code/lm/fedlora_dc.py"]
JOBS = {
    0: [P + ["profile", "--arms", "EBDFC-k0.4-clip", "--R", "1", "2", "4", "8", "12", "16", "24", "--T", "5", "--tag", "k"],
        P + ["run", "--arms", "EBDFC-k0.4-clip", "--worlds", "X", "--seeds", "100", "--hps", "1.0,0.5", "--T", "10",
             "--tag", "dcktime", "--node", "k"]],
    1: [P + ["equiv_fast", "--arms", "COVER-clip", "EBDFC-k0.4-clip", "EBDFC-k0.4-dq-tz-clip", "--worlds", "X",
             "--seeds", "100", "101", "102", "--hps", "1.0,0.5", "--T", "15", "--tag", "k"]],
}
worker = "import subprocess, sys\nfor c in {cmds}:\n    print('RUN', c, flush=True); subprocess.run(c)\n"
ps = [subprocess.Popen([sys.executable, "-c", worker.format(cmds=JOBS[g])], cwd=W,
                       env=dict(env, CUDA_VISIBLE_DEVICES=str(g))) for g in (0, 1)]
print("exit codes", [p.wait() for p in ps], flush=True)
for f in glob.glob(W + "/code/results/lm/*k*.jsonl"):
    if "lm2t" not in f:
        shutil.copy(f, "/kaggle/working/")
sh("ls -la /kaggle/working/")
