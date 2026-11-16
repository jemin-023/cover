#!/usr/bin/env bash
# Re-runs every numerical check of ACCEPTED claims. Skeleton: no claim is ACCEPTED yet.
# Usage: bash PROOF_PACKAGE/verify/verify.sh   (from anywhere)
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
PY="$ROOT/swarm/venv/bin/python"
[ -x "$PY" ] || PY=python3
echo "verify: python = $PY"
n=0
for s in "$HERE"/check_*.py; do
  [ -e "$s" ] || continue
  echo "== $s"; "$PY" "$s"; n=$((n+1))
done
echo "verify: $n checks run, all passed"
