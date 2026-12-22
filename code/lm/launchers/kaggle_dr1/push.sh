#!/usr/bin/env bash
# Push the DR1 dropout test run to a Kaggle account.  Usage (Git Bash, repo root):
#   KAGGLE_API_TOKEN=<path to a file holding that account's API token> bash code/lm/kaggle_dr1/push.sh <kaggle-username>
# Creates (or versions) the private dataset <user>/iitb-dr1-code (4 code files + 10 .npy shards), writes
# kernel-metadata.json for <user>/iitb-dr1 and pushes it on GPU T4 x2. Staging happens outside the repo.
set -euo pipefail
U="${1:?kaggle username}"
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
KG="$ROOT/.venv-lm/Scripts/kaggle"; [ -x "$KG" ] || KG=kaggle
ST="$(mktemp -d)"
win() { cygpath -w "$1" 2>/dev/null || echo "$1"; }   # Windows CLI needs backslash paths (upload cache file name)
cp "$ROOT"/code/lm/{fedlora.py,fedlora_dc.py,dc_arms.py,fedlora_dropout.py} "$ST"/
cp "$ROOT"/code/lm/data/*.npy "$ST"/
cat > "$ST/dataset-metadata.json" <<JSON
{"title": "iitb-dr1-code", "id": "$U/iitb-dr1-code", "licenses": [{"name": "CC0-1.0"}]}
JSON
if "$KG" datasets status "$U/iitb-dr1-code" >/dev/null 2>&1; then
  "$KG" datasets version -p "$(win "$ST")" -m "DR1 code + data" -r zip
else
  "$KG" datasets create -p "$(win "$ST")" -r zip
fi
for i in $(seq 1 30); do
  s="$("$KG" datasets status "$U/iitb-dr1-code" 2>&1 || true)"; echo "dataset status: $s"
  case "$s" in *ready*) break;; esac; sleep 10
done
cat > "$ROOT/code/lm/kaggle_dr1/kernel-metadata.json" <<JSON
{
  "id": "$U/iitb-dr1",
  "title": "iitb-dr1",
  "code_file": "kernel.py",
  "language": "python",
  "kernel_type": "script",
  "is_private": true,
  "enable_gpu": true,
  "enable_internet": true,
  "dataset_sources": ["$U/iitb-dr1-code"],
  "competition_sources": [],
  "kernel_sources": []
}
JSON
KDIR="$(mktemp -d)"; cp "$ROOT"/code/lm/kaggle_dr1/{kernel.py,kernel-metadata.json} "$KDIR"/
"$KG" kernels push -p "$(win "$KDIR")" --accelerator NvidiaTeslaT4
echo "pushed $U/iitb-dr1. Status: $KG kernels status $U/iitb-dr1"
echo "Fetch: D=\$(mktemp -d) && $KG kernels output $U/iitb-dr1 -p \$D"
rm -rf "$ST" "$KDIR"
