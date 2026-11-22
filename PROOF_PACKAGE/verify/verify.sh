#!/usr/bin/env bash
# Re-runs the numerical checks of the proved statements and the Lean build (2026-11-22; replaces the empty skeleton,
# audit item B02). Fails if any check fails or if no check ran.
# Usage: bash PROOF_PACKAGE/verify/verify.sh [--no-lean]   (from anywhere; uses tools/memguard.sh if present)
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
PY="$ROOT/swarm/venv/bin/python"
[ -x "$PY" ] || PY=python3
GUARD=""
[ -x "$ROOT/tools/memguard.sh" ] && GUARD="$ROOT/tools/memguard.sh -m 3G"
echo "verify: python = $PY"
CHECKS=(
  "code/check_identities.py"          # 02/03 algebraic identities
  "code/check_07_coverage.py"         # 07 coverage floor, Thm 7.1/7.1'/7.5 numbers
  "audit/numeric_checks_1.py"         # audit re-computation of every quoted closed-form number
  "swarm/optim/verify_o5b.py"         # O5b kappa(t0,t) formula vs Monte Carlo
)
n=0
LOG="$(mktemp)"
for s in "${CHECKS[@]}"; do
  echo "== $s"
  (cd "$(dirname "$ROOT/$s")" && $GUARD "$PY" "$ROOT/$s") > "$LOG" 2>&1 || { cat "$LOG"; echo "verify: FAILED $s"; exit 1; }
  if grep -q "FAIL" "$LOG"; then grep "FAIL" "$LOG"; echo "verify: FAILED $s"; exit 1; fi
  tail -2 "$LOG"
  n=$((n+1))
done
if [ "${1:-}" != "--no-lean" ] && [ -d "$ROOT/lean/.lake" ]; then
  echo "== lean: lake build Audit"
  (cd "$ROOT/lean" && PATH="$HOME/.elan/bin:$PATH" $GUARD lake build Audit 2>&1 | tail -1)
  n=$((n+1))
fi
rm -f "$LOG"
[ "$n" -gt 0 ] || { echo "verify: no checks ran"; exit 1; }
echo "verify: $n checks run, all passed"
