# Kaggle kernel LM13a (prereg code/results/lm/prereg_lm13.md, written 2026-12-09), account pandeyysurabhi. Frozen LM10/LM12 code, md5 asserted below.
# Frozen LM10 code + lm12_run.py (md5 asserted). GPU0 first runs check_inf.py (scope full); the kernel stops if it fails.
import glob, hashlib, json, os, shutil, subprocess, sys
import numpy as np
EXPECT = {'fedlora.py': 'e5e4be071253ae2d732dcbc2b375e8f0', 'fedlora_dc.py': '58f75c3274d1f036b9f8a2ad42fd00bc', 'dc_arms.py': '047ac69c5048b6fe4c697c5f7d18bc07', 'fedlora_inf.py': '7399a13355c8d203fc4800660b636eda', 'check_inf.py': 'f311995201fb64e13fb138d278532367', 'lm12_run.py': '579d46f0531c7b7c2fe643e0f277bde3'}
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
rc = subprocess.run([sys.executable, "code/lm/check_inf.py"], cwd=W, env=dict(env, CUDA_VISIBLE_DEVICES="0")).returncode
shutil.copy(W + "/code/results/lm/check_inf.jsonl", "/kaggle/working/check_inf.jsonl")
last = json.loads(open(W + "/code/results/lm/check_inf.jsonl").read().strip().splitlines()[-1])
print("check_inf exit", rc, "last row", last, flush=True)
assert rc == 0 and last.get("check") == "all" and last.get("ok") is True and last.get("scope") == "full", "check_inf failed: no LM12 seed is run"
rc = subprocess.run([sys.executable, "code/lm/lm12_run.py", "selftest"], cwd=W, env=dict(env, CUDA_VISIBLE_DEVICES="")).returncode
assert rc == 0, "lm12_run selftest failed"

INF = [sys.executable, "code/lm/fedlora_inf.py", "run", "--T", "40", "--stage", "tune"]
R12 = [sys.executable, "code/lm/lm12_run.py"]
COVER, NOVA, NAIVE = "COVER-rtr2-r0-clip", "FedNova-clip", "FedAvg-n"
WAITE = "full-same-rtr2-r0-clip"
pairs = lambda S: [S[i:i + 2] for i in range(0, len(S), 2)]
OUT = ("code/results/lm/lm13*_w*.jsonl", "code/results/lm/text_lm13*.jsonl", "code/results/lm/theta_lm13*.npz")


def worker_code(cmds):
    return ("import subprocess, shutil, glob\nfor c in %r:\n    print('RUN', c, flush=True)\n    for a in range(2):\n"
            "        if subprocess.run(c).returncode == 0: break\n"
            "    for p in %r:\n        for f in glob.glob(p): shutil.copy(f, '/kaggle/working/')\n" % (cmds, OUT))


def run_phase(cmds_by_gpu):
    ps = [subprocess.Popen([sys.executable, "-c", worker_code(c)], cwd=W, env=dict(env, CUDA_VISIBLE_DEVICES=str(g)))
          for g, c in cmds_by_gpu.items() if c]
    print("exit codes", [p.wait() for p in ps], flush=True)
    for p in OUT:
        for f in glob.glob(W + "/" + p):
            shutil.copy(f, "/kaggle/working/")

# LM13-A (prereg_lm13.md): extend the FedAvg-n tuning grid downward. One tag per lr0 (the resume key ignores lr0).
PRIOR = {'X|0.0632|1.0': [3.1393499642920304, 2], 'X|0.0632|3.1623': [3.1684323007178117, 2], 'X|0.02|1.0': [3.0820894157830185, 2], 'X|0.02|3.1623': [3.1109908781276916, 2], 'X|0.2|1.0': [3.2972684948538236, 2], 'X|0.2|3.1623': [3.3556795411598026, 2], 'X|0.6325|1.0': [3.3950522494578927, 2], 'X|0.6325|3.1623': [4.735651616374339, 2], 'QX|0.0632|1.0': [3.1564347392405114, 2], 'QX|0.0632|3.1623': [3.1707064367579667, 2], 'QX|0.02|1.0': [3.1052732190710355, 2], 'QX|0.02|3.1623': [3.133425612562285, 2], 'QX|0.2|1.0': [3.350740766630398, 2], 'QX|0.2|3.1623': [3.4462625684362695, 2], 'QX|0.6325|1.0': [3.563549479326864, 2], 'QX|0.6325|3.1623': [5.283904139481191, 2]}      # "world|lr0|eta_s": [mean F over seeds 236-237, n]  (LM11 + LM12 cells, from code/results/lm/lm12/lm12_selection.json)
TAG = {0.00632: "lm13c0a", 0.002: "lm13c0b"}
GRID_NEW = [(lr, es) for lr in (0.00632, 0.002) for es in (1.0, 3.1623)]
def c0_cmds(world, node):
    return [INF + ["--tag", TAG[lr], "--worlds", world, "--node", node, "--hps", f"{es},0.0", "--lr0", str(lr), "--arms", NAIVE,
                   "--seeds", "236", "237"] for lr, es in GRID_NEW]
run_phase({0: c0_cmds("X", "a0"), 1: c0_cmds("QX", "a1")})
rows = [json.loads(l) for f in glob.glob(W + "/code/results/lm/lm13c0*_w*.jsonl") for l in open(f)]
sel, table = {}, {}
for w in ("X", "QX"):
    cells = {}
    for k, (m, n) in PRIOR.items():
        ww, lr, es = k.split("|")
        if ww == w and n == 2:
            cells[(float(lr), float(es))] = m
    for lr, es in GRID_NEW:
        v = [r["xent"] if np.isfinite(r["xent"]) else 10.0 for r in rows
             if r["world"] == w and r["arm"] == NAIVE and abs(r["lr0"] - lr) < 1e-9 and abs(r["hp"][0] - es) < 1e-9 and r["seed"] in (236, 237)]
        if len(v) == 2:
            cells[(lr, es)] = float(np.mean(v))
    for (lr, es), m in cells.items():
        table[f"{w}|{lr}|{es}"] = m
    best = min((m, lr, es) for (lr, es), m in cells.items())          # ties -> smaller lr0, then smaller eta_s
    sel[w] = {"F": best[0], "lr0": best[1], "eta_s": best[2]}
print("GRID", json.dumps(table), flush=True)
print("SELECTION", sel, flush=True)
json.dump(dict(selection=sel, grid=table), open("/kaggle/working/lm13_selection.json", "w"))
jobs = []
for w in ("X", "QX"):
    s = sel[w]
    if (abs(s["lr0"] - 0.02) > 1e-9) or (abs(s["eta_s"] - 1.0) > 1e-9):
        jobs += [(w, s, sd) for sd in pairs([str(x) for x in range(238, 258)])]
print("A3 jobs", len(jobs), flush=True)
byg = {0: [], 1: []}
for i, (w, s, sd) in enumerate(jobs):
    byg[i % 2].append(INF + ["--tag", "lm13t", "--worlds", w, "--node", f"t{i % 2}", "--hps", f"{s['eta_s']},0.0", "--lr0", str(s["lr0"]),
                              "--arms", NAIVE, "--seeds"] + sd)
if jobs:
    run_phase(byg)
