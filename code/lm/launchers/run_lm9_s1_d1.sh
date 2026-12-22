#!/bin/bash
# LM9 CONFIRMATORY, secondary world S1 (prereg code/results/lm/prereg_lm9.md, frozen ea85741), d1 RTX A400 bf16, tag lm9,
# seeds 170-189. Two seeds at a time, all four arms (hp flags as code/lm/launchers/kaggle_lm9/kernel.py). Rows: lm9_wd0.jsonl.
cd ~/iitb
md5sum -c - <<'MD5' || { echo "frozen code mismatch"; exit 1; }
e5e4be071253ae2d732dcbc2b375e8f0  code/lm/fedlora.py
58f75c3274d1f036b9f8a2ad42fd00bc  code/lm/fedlora_dc.py
047ac69c5048b6fe4c697c5f7d18bc07  code/lm/dc_arms.py
MD5
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 TORCHINDUCTOR_COMPILE_THREADS=8 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
P="taskset -c 0-7 tools/memguard.sh .venv-lm/bin/python code/lm/fedlora_dc.py run --T 40 --tag lm9 --node d --worlds S1"
for s in 170 172 174 176 178 180 182 184 186 188; do
  t=$((s + 1))
  $P --stage eval --tune_tag lm2t --hp_arm COVER-clip --arms COVER-rtr2-r0-clip COVER-tr2-clip --seeds $s $t
  $P --stage eval --tune_tag lm2t --arms FedNova-clip --seeds $s $t
  $P --stage tune --hps 1.0,0.0 --arms FedAvg-n --seeds $s $t
done
echo "[$(date '+%F %T')] lm9 S1 done"
