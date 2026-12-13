#!/usr/bin/env bash
# One-time Lean setup inside WSL Ubuntu for the Windows laptop (run from WSL). Creates ~/iitb_lean (a copy of lean/, built on the
# Linux filesystem because /mnt/d is slow), installs elan, fetches the Mathlib cache. Writes ~/iitb_lean/.setup_done when finished.
set -uo pipefail
LOG=$HOME/lean_setup.log
exec > >(tee -a "$LOG") 2>&1
echo "== start $(date)"
rm -f "$HOME/iitb_lean/.setup_done" "$HOME/iitb_lean/.setup_failed"
if [ ! -x "$HOME/.elan/bin/lake" ]; then
  curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none || { echo FAIL elan; touch "$HOME/iitb_lean_setup_failed"; exit 1; }
fi
export PATH=$HOME/.elan/bin:$PATH
mkdir -p "$HOME/iitb_lean"
(cd /mnt/d/iitb/lean && tar cf - --exclude=.lake .) | tar xf - -C "$HOME/iitb_lean"
cd "$HOME/iitb_lean"
cat lean-toolchain
lake --version || { echo FAIL toolchain; touch .setup_failed; exit 1; }
lake exe cache get || { echo "cache get failed (retry once)"; sleep 5; lake exe cache get || { touch .setup_failed; exit 1; }; }
time lake build Audit.Axioms 2>&1 | tail -5 || true
touch .setup_done
echo "== done $(date)"
