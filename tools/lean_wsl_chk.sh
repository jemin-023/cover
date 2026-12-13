#!/usr/bin/env bash
# Lean check for the Windows laptop (the repo's lean/chk.sh assumes Jemin's Linux box). Runs in WSL Ubuntu on a Linux-side copy ~/iitb_lean.
# From PowerShell / Bash on Windows:
#   wsl -d Ubuntu -- bash /mnt/d/iitb/tools/lean_wsl_chk.sh build Audit/D8Foo.lean      # lake build of one module; prints errors + sorry warnings
#   wsl -d Ubuntu -- bash /mnt/d/iitb/tools/lean_wsl_chk.sh run   Audit/D8Foo.lean      # lake env lean <file>: prints #print axioms output
#   wsl -d Ubuntu -- bash /mnt/d/iitb/tools/lean_wsl_chk.sh status                       # is the one-time setup finished?
# Builds are serialised with flock (WSL has ~11 GB RAM; one Mathlib build needs 2-4 GB), so two agents can call it at the same time.
# It syncs D:\iitb\lean\Audit and Audit.lean into ~/iitb_lean first. The edit target stays D:\iitb\lean (never edit ~/iitb_lean).
export PATH=$HOME/.elan/bin:$PATH
L=$HOME/iitb_lean
mode=${1:-status}
if [ "$mode" = status ]; then
  if [ -f "$L/.setup_done" ]; then echo "lean setup: DONE"; elif [ -f "$L/.setup_failed" ]; then echo "lean setup: FAILED (see ~/lean_setup.log)"; else echo "lean setup: still running (tail ~/lean_setup.log)"; fi
  exit 0
fi
[ -f "$L/.setup_done" ] || { echo "Lean setup not finished yet; use the Kaggle CPU lean kernel (code/lean_kaggle) or wait. tail ~/lean_setup.log"; exit 3; }
(cd /mnt/d/iitb/lean && tar cf - Audit Audit.lean) | tar xf - -C "$L"
cd "$L" || exit 2
f=$2
mod=$(echo "${f%.lean}" | tr '/' '.')
exec 9>"$HOME/.lean_build.lock"
flock 9
if [ "$mode" = build ]; then
  lake build "$mod" 2>&1 | grep -v "^trace:\|local changes\|^  /home\|^✔\|^⣿" | awk '/error:/ {p=1} /warning:/ {if ($0 ~ /declaration uses/) print; p=0; next} p {print} END {}' | head -${3:-120}
  echo "lake build exit: ${PIPESTATUS[0]}"
else
  lake env lean "$f" 2>&1 | grep -v "^trace:\|local changes\|^  /home" | head -${3:-200}
fi
