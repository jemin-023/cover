# Kaggle CPU kernel: full Lean build of lean/ (Lean 4.36.0 + pinned Mathlib), as agent.md requires:
#   lake build Audit && lake env lean Audit/Axioms.lean ; scan for sorry/admit/axiom/native_decide.
# The repo's lean/ folder arrives as lean.tgz.b64 in this account's dataset (base64, so Kaggle does not unpack it).
import base64, glob, io, os, re, subprocess, tarfile, time
T0 = time.time()
W = "/kaggle/working"
src = glob.glob("/kaggle/input/**/lean.tgz.b64", recursive=True)[0]
tarfile.open(fileobj=io.BytesIO(base64.b64decode(open(src).read())), mode="r:gz").extractall(W)
L = W + "/lean"
env = dict(os.environ, PATH=os.path.expanduser("~/.elan/bin") + ":" + os.environ["PATH"])
def sh(c, log=None):
    print("$", c, flush=True)
    r = subprocess.run(c, shell=True, cwd=L, env=env, capture_output=True, text=True)
    out = r.stdout + r.stderr
    if log: open(W + "/" + log, "w").write(out)
    print(out[-4000:], flush=True); print("rc", r.returncode, f"t={time.time()-T0:.0f}s", flush=True)
    return r.returncode, out
sh("curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none")
sh("cat lean-toolchain && lake --version")
sh("lake exe cache get", "cache_get.log")
rc_b, out_b = sh("lake build Audit", "build_2026-12-10.log")
rc_a, out_a = sh("lake env lean Audit/Axioms.lean", "axioms_2026-12-10.log")
lines = [l for l in out_a.splitlines() if "depends on axioms" in l or "does not depend on any axioms" in l]
std = {"propext", "Classical.choice", "Quot.sound"}
bad = []
for l in lines:
    m = re.search(r"\[(.*)\]", l)
    ax = {a.strip() for a in m.group(1).split(",")} if m else set()
    if not ax <= std: bad.append(l)
_, scan = sh(r"grep -rnwE 'sorry|admit|native_decide' Audit/ || true; grep -rnE '^\s*axiom ' Audit/ || true")
summary = (f"build rc {rc_b}; axioms rc {rc_a}; #print axioms lines {len(lines)}; non-standard {len(bad)}\n"
           + "\n".join(bad) + f"\nscan:\n{scan.strip() or '(none)'}\n")
open(W + "/lean_summary.txt", "w").write(summary); print(summary, flush=True)
