import os, glob, shutil, subprocess, sys
src = os.path.dirname(glob.glob("/kaggle/input/**/curvature.py", recursive=True)[0])
W = "/kaggle/working/lm"; os.makedirs(W + "/data", exist_ok=True)
for f in os.listdir(src):
    shutil.copy(os.path.join(src, f), os.path.join(W, "data" if f.endswith(".npy") else "", f))
sh = lambda c: subprocess.run(c, shell=True)
sh("nvidia-smi --query-gpu=name,memory.total --format=csv")
sh("pip uninstall -y torchao >/dev/null 2>&1; pip install -q transformers==5.20.2 peft==0.21.2")
env = dict(os.environ, FEDLORA_COMPILE="0", FEDLORA_AMP="bf16")
r = subprocess.run([sys.executable, "curvature.py", "/kaggle/working/smoke.jsonl", "4", "100"], cwd=W,
                   env=dict(env, CURV_CFG="1,2,2", CUDA_VISIBLE_DEVICES="0"))
if r.returncode != 0:
    sys.exit("smoke test failed")
ps = [subprocess.Popen([sys.executable, "curvature.py", f"/kaggle/working/curv_gpu{g}.jsonl", cl, "100"], cwd=W,
                       env=dict(env, CUDA_VISIBLE_DEVICES=str(g))) for g, cl in ((0, "0,2,4"), (1, "1,3"))]
codes = [p.wait() for p in ps]
print("exit codes", codes)
sh("cat /kaggle/working/curv_gpu*.jsonl > /kaggle/working/curv_all.jsonl; wc -l /kaggle/working/curv_all.jsonl")
