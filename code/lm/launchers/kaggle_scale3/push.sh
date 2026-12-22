#!/usr/bin/env bash
# Push SCALE3 (prereg code/results/lm/prereg_scale3.md) to one Kaggle account. Usage (Git Bash, repo root):
#   KAGGLE_CONFIG_DIR=<dir holding that account's kaggle.json> bash code/lm/kaggle_scale3/push.sh <user> <node> <gpu0 seeds> <gpu1 seeds>
#   e.g. ... push.sh pandeyysurabhi a "271 272" "273 274"
# Creates (or versions) the private dataset <user>/iitb-scale3-code (4 frozen .py files, TinyLlama data as dl_*.npy,
# scale3_seeds.json) and pushes kernel <user>/iitb-scale3 on GPU T4 x2. Staging happens outside the repo.
set -euo pipefail
U="${1:?user}"; NODE="${2:?node}"; G0="${3:-}"; G1="${4:-}"
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
KG="$ROOT/.venv-lm/Scripts/kaggle"; [ -x "$KG" ] || KG=kaggle
win() { cygpath -w "$1" 2>/dev/null || echo "$1"; }
ST="$(mktemp -d)"; KDIR="$(mktemp -d)"
cp "$ROOT"/code/lm/{fedlora.py,fedlora_dc.py,dc_arms.py,fedlora_scale.py} "$ST"/
for f in "$ROOT"/code/lm/data_llama/*.npy; do cp "$f" "$ST/dl_$(basename "$f")"; done
js() { [ -z "$1" ] && echo "[]" || echo "[$(echo "$1" | sed 's/ \+/, /g')]"; }
echo "{\"node\": \"$NODE\", \"0\": $(js "$G0"), \"1\": $(js "$G1")}" > "$ST/scale3_seeds.json"; cat "$ST/scale3_seeds.json"
echo "{\"title\": \"iitb-scale3-code\", \"id\": \"$U/iitb-scale3-code\", \"licenses\": [{\"name\": \"CC0-1.0\"}]}" > "$ST/dataset-metadata.json"
if "$KG" datasets status "$U/iitb-scale3-code" >/dev/null 2>&1; then
  "$KG" datasets version -p "$(win "$ST")" -m "SCALE3 code + data" -r zip
else
  "$KG" datasets create -p "$(win "$ST")" -r zip
fi
for i in $(seq 1 30); do
  s="$("$KG" datasets status "$U/iitb-scale3-code" 2>&1 || true)"; echo "dataset status: $s"
  case "$s" in *ready*) break;; esac; sleep 10
done
cp "$ROOT/code/lm/kaggle_scale3/kernel.py" "$KDIR/"
cat > "$KDIR/kernel-metadata.json" <<JSON
{"id": "$U/iitb-scale3", "title": "iitb-scale3", "code_file": "kernel.py", "language": "python", "kernel_type": "script",
 "is_private": true, "enable_gpu": true, "enable_internet": true, "dataset_sources": ["$U/iitb-scale3-code"],
 "competition_sources": [], "kernel_sources": []}
JSON
"$KG" kernels push -p "$(win "$KDIR")" --accelerator NvidiaTeslaT4
echo "pushed $U/iitb-scale3 (node $NODE)"
rm -rf "$ST" "$KDIR"
