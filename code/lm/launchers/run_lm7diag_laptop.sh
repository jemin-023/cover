#!/bin/bash
# LM7 diagnostic (exploratory, NOT confirmatory): COVER-clip seeds that diverged/degraded on Kaggle T4 fp16, rerun on the laptop.
cd ~/Projects/iitb
while tmux has-session -t lm7x 2>/dev/null; do sleep 60; done
P="taskset -c 11 tools/memguard.sh -m 3G .venv-lm/bin/python code/lm/fedlora_dc.py run --stage eval --tune_tag lm2t --T 40 --node L --arms COVER-clip"
OMP_NUM_THREADS=1 $P --tag lm7diag --worlds X --seeds 148 144 147 139 143 149
OMP_NUM_THREADS=1 $P --tag lm7diag --worlds H --seeds 148
OMP_NUM_THREADS=1 FEDLORA_AMP=fp16 FEDLORA_COMPILE=0 $P --tag lm7diag16 --worlds X --seeds 148 147
echo "[$(date '+%F %T')] diag done"
