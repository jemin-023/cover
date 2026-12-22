#!/usr/bin/env bash
# Laptop GPU, after run_dq2_laptop2.sh (2026-11-27, dev pilot, NOT confirmatory): the defended DQ arm in worlds X and L
# (tag dcpL, seeds 100-102, T=40, hp 1.0,0.5) for comparison with the Kaggle dcp rows of the uncapped DQ arm.
set -u
cd "$(dirname "$0")/../../.."
while tmux has-session -t =gpu2 2>/dev/null; do sleep 30; done
PY=".venv-lm/bin/python"
taskset -c 11 tools/memguard.sh -m 3G $PY code/lm/fedlora_dc.py run --stage tune --worlds X L --T 40 --hps 1.0,0.5 --node L \
  --arms EBDFC-k0.4-dq-tz-cap2-shat-clip --seeds 100 101 102 --tag dcpL
echo "QUEUE3 DONE $(date)"
