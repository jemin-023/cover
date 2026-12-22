#!/usr/bin/env bash
# LM1, remaining stages, reordered so world S1 can be offloaded to the Kaggle box (same jobs and seeds as run_lm1.sh;
# every stage is resumable and skips jobs already present in code/results/lm/<tag>_w*.jsonl, including copied-back ones).
# Usage: run_lm1b.sh [PID-to-wait-for]
set -euo pipefail
cd "$(dirname "$0")/../../.."
PY=.venv-lm/bin/python
F=code/lm/fedlora.py
EVAL="--stage eval --tune_tag lm1t --tag lm1e --seeds 60 61 62 63 64 65 66 67 68 69"
if [ -n "${1:-}" ]; then while kill -0 "$1" 2>/dev/null; do sleep 10; done; fi
$PY $F run $EVAL --worlds X --arms FedNova COVER top-same --keep_theta        # no-op if already complete
$PY $F run $EVAL --worlds X --arms FedAvg-n --naive_plain
$PY $F run --stage tune --tag lm1t --worlds H --arms FedNova COVER
$PY $F run $EVAL --worlds H --arms FedNova COVER --keep_theta
[ -e code/results/lm/S1_OFFLOADED ] && { echo "S1 offloaded to Kaggle; local done"; echo "LM1 ALL DONE"; exit 0; }
$PY $F run --stage tune --tag lm1t --worlds S1 --arms FedNova COVER
$PY $F run $EVAL --worlds S1 --arms FedNova COVER --keep_theta
echo "LM1 ALL DONE"
