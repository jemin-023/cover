#!/usr/bin/env bash
# usage: lean/chk.sh Audit/File.lean [maxlines]  — build one module (memory-guarded); print only errors and sorry warnings
export PATH=$HOME/.elan/bin:$PATH
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here"
mod=$(echo "${1%.lean}" | tr '/' '.')
"$here/../tools/memguard.sh" lake build "$mod" 2>&1 | grep -v "^trace:\|local changes\|^  /home\|^✔\|^⣿" | awk '
/error:/ {p=1} /warning:/ {if ($0 ~ /declaration uses/) print; p=0; next} p {print}' | head -${2:-80}
