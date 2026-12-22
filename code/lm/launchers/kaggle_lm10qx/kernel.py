# Kaggle kernel: LM10 CONFIRMATORY, world QX (prereg code/results/lm/prereg_lm10.md, frozen 2026-11-28): main (3 arms x seeds 190-209)
# then leave-one-out (client 0 excluded, 3 arms x seeds 190-199), account pandeyysurabhi. fedlora_inf.py (influence ledger) on the
# reference path of fedlora_dc.py, T4 fp16, no compile. GPU0 first runs code/lm/check_inf.py (all checks, scope "full") and the
# kernel stops if it fails. Arms: COVER = COVER-rtr2-r0-clip (1.0, 0.5); FedNova-clip (0.3, 0.5) (X's lm2t pick); FedAvg-n (1.0, 0.0).
# GPU0: main seeds 190-199, then LOO 190-194; GPU1: main 200-209, then LOO 195-199 (all arms of a seed on one GPU; same machine type).
import glob, hashlib, json, os, shutil, subprocess, sys
EXPECT = {"fedlora.py": "e5e4be071253ae2d732dcbc2b375e8f0", "fedlora_dc.py": "58f75c3274d1f036b9f8a2ad42fd00bc",
          "dc_arms.py": "047ac69c5048b6fe4c697c5f7d18bc07",
          "fedlora_inf.py": "7399a13355c8d203fc4800660b636eda", "check_inf.py": "f311995201fb64e13fb138d278532367"}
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
# acceptance first (used seed 100 only), GPU0
rc = subprocess.run([sys.executable, "code/lm/check_inf.py"], cwd=W, env=dict(env, CUDA_VISIBLE_DEVICES="0")).returncode
shutil.copy(W + "/code/results/lm/check_inf.jsonl", "/kaggle/working/check_inf.jsonl")
last = json.loads(open(W + "/code/results/lm/check_inf.jsonl").read().strip().splitlines()[-1])
print("check_inf exit", rc, "last row", last, flush=True)
assert rc == 0 and last.get("check") == "all" and last.get("ok") is True and last.get("scope") == "full", "check_inf failed: no LM10 seed is run"

BASE = [sys.executable, "code/lm/fedlora_inf.py", "run", "--T", "40", "--tag", "lm10", "--stage", "tune", "--worlds", "QX"]
HP = {"COVER-rtr2-r0-clip": "1.0,0.5", "FedNova-clip": "0.3,0.5", "FedAvg-n": "1.0,0.0"}


def cmds(g, main_seeds, loo_seeds):
    out = []
    for loo, seeds in ((False, main_seeds), (True, loo_seeds)):
        S = [str(s) for s in seeds]
        for i in range(0, len(S), 2):          # two seeds at a time, all three arms
            sd = S[i:i + 2]
            for a, hp in HP.items():
                out.append(BASE + ["--node", f"s{g}", "--hps", hp, "--arms", a] + (["--exclude", "0"] if loo else [])
                           + ["--seeds"] + sd)
    return out


worker = ("import subprocess, sys, shutil, glob\nfor c in {cmds}:\n    print('RUN', c, flush=True)\n    for a in range(2):\n"
          "        if subprocess.run(c).returncode == 0: break\n"
          "    for f in glob.glob('code/results/lm/lm10_ws*.jsonl'): shutil.copy(f, '/kaggle/working/')\n")
ps = [subprocess.Popen([sys.executable, "-c", worker.format(cmds=cmds(g, ms, ls))], cwd=W,
                       env=dict(env, CUDA_VISIBLE_DEVICES=str(g)))
      for g, ms, ls in ((0, range(190, 200), range(190, 195)), (1, range(200, 210), range(195, 200)))]
print("exit codes", [p.wait() for p in ps], flush=True)
for f in glob.glob(W + "/code/results/lm/lm10_ws*.jsonl"):
    shutil.copy(f, "/kaggle/working/")
sh("wc -l /kaggle/working/lm10_ws*.jsonl")
