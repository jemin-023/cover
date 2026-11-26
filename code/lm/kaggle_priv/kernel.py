# Kaggle CPU kernel: research direction #3 (privacy / SecAgg) M0 dev numerics (doc 02_math/13, swarm/privacy/SUMMARY).
# check_eq.py (seed 8390 equivalence), run.py (tune 8300, eval 8310), analyze.py. Outputs copied to /kaggle/working/out.
import glob, os, shutil, subprocess, sys, tarfile
W = "/kaggle/working/iitb"
os.makedirs(W, exist_ok=True)
tg = glob.glob("/kaggle/input/**/swarm_priv.tgz", recursive=True)
if tg:
    tarfile.open(tg[0]).extractall(W)
else:                                   # Kaggle may have unpacked the archive
    p = glob.glob("/kaggle/input/**/swarm/privacy/psim.py", recursive=True)[0]
    shutil.copytree(os.path.dirname(os.path.dirname(p)), W + "/swarm", dirs_exist_ok=True)
P = W + "/swarm/privacy"
os.makedirs(P + "/out", exist_ok=True)
n = str(os.cpu_count())
print("cpus", n, flush=True)
def sh(c, log):
    with open(P + "/out/" + log, "w") as f:
        r = subprocess.run([sys.executable] + c, cwd=P, stdout=f, stderr=subprocess.STDOUT)
    print(c, "->", r.returncode, flush=True)
    shutil.copytree(P + "/out", "/kaggle/working/out", dirs_exist_ok=True)
    return r.returncode
sh(["check_eq.py", "100", n], "check_eq.out")
sh(["run.py", "out", n], "run.log")
sh(["analyze.py", "out"], "analyze.log")
subprocess.run("tail -50 /kaggle/working/out/*.out /kaggle/working/out/analyze.log", shell=True)
