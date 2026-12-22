#!/bin/bash
# LM7 diagnostic part 2 (exploratory): is the seed-148 degradation in fedlora_dc.run_ref also in the frozen fedlora.run?
cd ~/Projects/iitb
export OMP_NUM_THREADS=1
G="taskset -c 11 tools/memguard.sh -m 3G .venv-lm/bin/python"
$G code/lm/fedlora.py run --stage eval --tune_tag lm2t --arms COVER-clip --worlds X --seeds 148 --tag lm7diagfl --node L
$G code/lm/fedlora_dc.py run --stage eval --tune_tag lm2t --T 40 --node L --arms COVER-clip --tag lm7diag --worlds X --seeds 147 139
$G code/lm/fedlora.py run --stage eval --tune_tag lm2t --arms COVER-clip --worlds X --seeds 147 --tag lm7diagfl --node L
echo "[$(date '+%F %T')] diag2 done"
