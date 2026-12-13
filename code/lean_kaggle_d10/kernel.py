# Kaggle CPU kernel (D10, 2026-12-13): build ONE Lean module of lean/ (Lean 4.36.0 + pinned Mathlib) and print its axioms.
# Fallback while the WSL Mathlib cache download is stalled. lean/ arrives as lean.tgz.b64 (base64, so Kaggle does not unpack it).
import base64, glob, io, os, subprocess, tarfile, time
T0 = time.time()
W = "/kaggle/working"
src = glob.glob("/kaggle/input/**/lean.tgz.b64", recursive=True)[0]
tarfile.open(fileobj=io.BytesIO(base64.b64decode(open(src).read())), mode="r:gz").extractall(W)
L = W + "/lean"
MOD = open(glob.glob("/kaggle/input/**/module.txt", recursive=True)[0]).read().strip()
env = dict(os.environ, PATH=os.path.expanduser("~/.elan/bin") + ":" + os.environ["PATH"])
def sh(c, log=None):
    print("$", c, flush=True)
    r = subprocess.run(c, shell=True, cwd=L, env=env, capture_output=True, text=True)
    out = r.stdout + r.stderr
    if log: open(W + "/" + log, "w").write(out)
    print(out[-6000:], flush=True); print("rc", r.returncode, f"t={time.time()-T0:.0f}s", flush=True)
    return r.returncode, out
sh("curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none")
sh("cat lean-toolchain && lake --version")
sh("lake exe cache get", "cache_get.log")
rc_b, out_b = sh(f"lake build {MOD}", "build.log")
ax = glob.glob(L + "/AxD10.lean")
rc_a, out_a = sh("lake env lean AxD10.lean", "axioms.log") if ax else (None, "")
_, scan = sh(r"grep -nwE 'sorry|admit|native_decide' " + MOD.replace('.', '/') + ".lean || true; grep -nE '^[[:space:]]*axiom ' " + MOD.replace('.', '/') + ".lean || true")
open(W + "/lean_summary.txt", "w").write(f"module {MOD}\nbuild rc {rc_b}\naxioms rc {rc_a}\n{out_a}\nscan:\n{scan.strip() or '(none)'}\n")
import shutil
shutil.rmtree(L, ignore_errors=True)        # keep the kernel output small (the Mathlib cache is ~5 GB)
