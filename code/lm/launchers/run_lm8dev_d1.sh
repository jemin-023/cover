#!/bin/bash
# LM8 dev share on d1 (exploratory; LM7 bad seeds 139/143/149, already used): COVER-tr2-clip vs COVER-clip, X, A400 bf16.
cd ~/iitb
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 TORCHINDUCTOR_COMPILE_THREADS=8 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
R="taskset -c 0-7 tools/memguard.sh .venv-lm/bin/python code/lm/fedlora_dc.py run --stage tune --T 40 --node d --tag lm8dev --hps 1.0,0.5 --worlds X"
for s in 149 143 139; do $R --arms COVER-tr2-clip COVER-clip --seeds $s; done
echo "[$(date "+%F %T")] d1 lm8dev done"
