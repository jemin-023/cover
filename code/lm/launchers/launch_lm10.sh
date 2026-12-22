#!/usr/bin/env bash
# LM10 launch (prereg code/results/lm/prereg_lm10.md). Run from anywhere inside the repo AFTER the acceptance kernel
# pandeyysurabhi/iitb-lm10chk (check_inf.py on a T4, used seed 100) is COMPLETE. Steps:
#   1. fetch its output into a fresh temp dir, require the last check row {"check": "all", "ok": true, "scope": "full"};
#   2. require that the md5s of fedlora_inf.py / check_inf.py the kernel printed equal the local files (the datasets hold them);
#   3. fill the md5s into both kernels (and print the line for the prereg "Code md5s at launch");
#   4. push kaggle_lm10qx (kaggle-surabhi) and kaggle_lm10q (kaggle, jeminm). Queue behind LM9 as Kaggle allows.
# The prereg line is NOT edited here: fill it by hand and commit (hash goes in WORKLOG).
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
L=code/lm
D=$(mktemp -d)
kaggle-surabhi kernels output pandeyysurabhi/iitb-lm10chk -p "$D"
python3 - "$D/check_inf.jsonl" <<'EOF'
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
last = rows[-1]
assert last["check"] == "all" and last["ok"] is True and last["scope"] == "full", last
print("check_inf: all", len(rows) - 1, "checks ok, scope", last["scope"], "device", last.get("device"))
EOF
mkdir -p code/results/lm/lm10
cp "$D/check_inf.jsonl" code/results/lm/lm10/check_inf.jsonl
cp "$D"/*.log code/results/lm/lm10/ 2>/dev/null || true
M_INF=$(md5sum $L/fedlora_inf.py | cut -d' ' -f1)
M_CHK=$(md5sum $L/check_inf.py | cut -d' ' -f1)
M_ANA=$(md5sum $L/analyze_lm10.py | cut -d' ' -f1)
for f in "$D"/*.log; do
  grep -q "fedlora_inf.py md5 $M_INF" "$f" && grep -q "check_inf.py md5 $M_CHK" "$f" || { echo "md5 of the checked files differs from the local files: re-version the datasets and re-run the check"; exit 1; }
done
sed -i "s/FILL_FEDLORA_INF/$M_INF/; s/FILL_CHECK_INF/$M_CHK/" $L/launchers/kaggle_lm10qx/kernel.py $L/launchers/kaggle_lm10q/kernel.py
echo "Code md5s at launch: fedlora_inf.py $M_INF, check_inf.py $M_CHK, analyze_lm10.py $M_ANA"
kaggle-surabhi kernels push -p $L/launchers/kaggle_lm10qx
kaggle kernels push -p $L/launchers/kaggle_lm10q
