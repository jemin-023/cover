#!/bin/bash
# LM9 CONFIRMATORY completion on d1 (prereg code/results/lm/prereg_lm9.md, frozen ea85741; execution note 2026-11-30), RTX A400
# bf16, tag lm9, node d (rows in lm9_wd0.jsonl, which already holds S1). Order: X seeds not finished on Kaggle (174-179, 184-189),
# then H 170-189, then L, then Q. Two seeds at a time, all four arms of a seed on this GPU; hp flags as the Kaggle kernels
# (X/H: lm2t picks; L/Q: tune 1.0,0.5 as kaggle_lm9ql). Resumable: the runner skips finished keys.
cd ~/iitb
md5sum -c - <<'MD5' || { echo "frozen code mismatch"; exit 1; }
e5e4be071253ae2d732dcbc2b375e8f0  code/lm/fedlora.py
58f75c3274d1f036b9f8a2ad42fd00bc  code/lm/fedlora_dc.py
047ac69c5048b6fe4c697c5f7d18bc07  code/lm/dc_arms.py
MD5
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 TORCHINDUCTOR_COMPILE_THREADS=8 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
P="taskset -c 0-7 tools/memguard.sh .venv-lm/bin/python code/lm/fedlora_dc.py run --T 40 --tag lm9 --node d"
xh() {  # world, seed pairs
  w=$1; shift
  for s in "$@"; do t=$((s + 1))
    $P --worlds $w --stage eval --tune_tag lm2t --hp_arm COVER-clip --arms COVER-rtr2-r0-clip COVER-tr2-clip --seeds $s $t
    $P --worlds $w --stage eval --tune_tag lm2t --arms FedNova-clip --seeds $s $t
    $P --worlds $w --stage tune --hps 1.0,0.0 --arms FedAvg-n --seeds $s $t
  done; echo "[$(date '+%F %T')] lm9 $w done"; }
lq() {
  w=$1
  for s in 170 172 174 176 178 180 182 184 186 188; do t=$((s + 1))
    $P --worlds $w --stage tune --hps 1.0,0.5 --arms COVER-rtr2-r0-clip COVER-tr2-clip --seeds $s $t
    $P --worlds $w --stage tune --hps 1.0,0.5 --arms FedNova-clip --seeds $s $t
    $P --worlds $w --stage tune --hps 1.0,0.0 --arms FedAvg-n --seeds $s $t
  done; echo "[$(date '+%F %T')] lm9 $w done"; }
xh X 174 176 178 184 186 188
xh H 170 172 174 176 178 180 182 184 186 188
lq L
lq Q
echo "[$(date '+%F %T')] lm9 rest done"
