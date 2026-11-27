#!/bin/bash
# LM8 CONFIRMATORY, secondary world S1 (prereg code/results/lm/prereg_lm8.md), d1 RTX A400 bf16, tag lm8, seeds 150-169.
# Starts when the d1 dev queue (tmux lm8dev2) has finished. Two seeds at a time, all three arms.
cd ~/iitb
while tmux has-session -t lm8dev2 2>/dev/null; do sleep 60; done
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 TORCHINDUCTOR_COMPILE_THREADS=8 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
P="taskset -c 0-7 tools/memguard.sh .venv-lm/bin/python code/lm/fedlora_dc.py run --stage eval --tune_tag lm2t --T 40 --tag lm8 --node d --worlds S1"
for s in 150 152 154 156 158 160 162 164 166 168; do
  t=$((s + 1))
  $P --arms COVER-clip COVER-tr2-clip --hp_arm COVER-clip --seeds $s $t
  $P --arms FedNova-clip --seeds $s $t
done
echo "[$(date '+%F %T')] lm8 S1 done"
