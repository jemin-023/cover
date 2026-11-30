# Kaggle kernel: LM9 COMPLETION (prereg code/results/lm/prereg_lm9.md, frozen ea85741): X seeds not finished by the cancelled
# jeminm/iitb-lm9 (X 170-173, 180-183 done) then H 170-189. Same machine type, same seeds, same commands (prereg rule: no new seeds).
# path of fedlora_dc.py, T4 fp16, no compile. Arms: SAFE2 = COVER-rtr2-r0-clip and COVER-tr2-clip at COVER-clip's LM2 pick
# (1.0, 0.5); FedNova-clip at its LM2 pick (lm2t: X 0.3,0.5; H 1.0,0.5); FedAvg-n (1.0, 0.0, --stage tune).
# Seeds 170-189 (GPU0: 170-179, GPU1: 180-189; all arms of a seed on the same GPU type); tag lm9.
import glob, hashlib, os, shutil, subprocess, sys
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
sh = lambda c: subprocess.run(c, shell=True)
sh("nvidia-smi --query-gpu=name,memory.total --format=csv")
sh("pip uninstall -y torchao >/dev/null 2>&1; pip install -q transformers==5.20.2 peft==0.21.2")
env = dict(os.environ, FEDLORA_AMP="fp16", FEDLORA_COMPILE="0", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True")
BASE = [sys.executable, "code/lm/fedlora_dc.py", "run", "--T", "40", "--tag", "lm9"]
PLAN = {0: (("X", range(174, 180)), ("H", range(170, 180))), 1: (("X", range(184, 190)), ("H", range(180, 190)))}


def cmds(g, _):
    out = []
    for w, seeds in PLAN[g]:
        S = [str(s) for s in seeds]
        for i in range(0, len(S), 2):      # two seeds at a time, all four arms, so finished quadruples accumulate evenly
            sd = S[i:i + 2]
            n = ["--worlds", w, "--node", f"r{g}"]   # files lm9_wr*.jsonl: no name clash with the fetched lm9_wk*
            out.append(BASE + n + ["--stage", "eval", "--tune_tag", "lm2t", "--hp_arm", "COVER-clip",
                                   "--arms", "COVER-rtr2-r0-clip", "COVER-tr2-clip", "--seeds"] + sd)
            out.append(BASE + n + ["--stage", "eval", "--tune_tag", "lm2t", "--arms", "FedNova-clip", "--seeds"] + sd)
            out.append(BASE + n + ["--stage", "tune", "--hps", "1.0,0.0", "--arms", "FedAvg-n", "--seeds"] + sd)
    return out


worker = ("import subprocess, sys, shutil, glob\nfor c in {cmds}:\n    print('RUN', c, flush=True)\n    for a in range(2):\n"
          "        if subprocess.run(c).returncode == 0: break\n"
          "    for f in glob.glob('code/results/lm/lm9_*.jsonl'): shutil.copy(f, '/kaggle/working/')\n")
ps = [subprocess.Popen([sys.executable, "-c", worker.format(cmds=cmds(g, sds))], cwd=W,
                       env=dict(env, CUDA_VISIBLE_DEVICES=str(g)))
      for g, sds in ((0, range(170, 180)), (1, range(180, 190)))]
print("exit codes", [p.wait() for p in ps], flush=True)
for f in glob.glob(W + "/code/results/lm/lm9_*.jsonl"):
    shutil.copy(f, "/kaggle/working/")
sh("wc -l /kaggle/working/lm9_*.jsonl")
