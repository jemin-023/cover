#!/bin/bash
# LM8 dev share on d1, reordered (exploratory; LM7 seeds, already used). Waits for the running COVER-clip 149 row, stops
# the first queue, then: fp16 check, normal-seed pairs, H148 pair, more bad-seed pairs, FedNova-clip references.
cd ~/iitb
F=code/results/lm/lm8dev_wd0.jsonl
until grep -q "\"arm\": \"COVER-clip\", \"seed\": 149" $F 2>/dev/null; do sleep 5; done
tmux kill-session -t lm8dev; sleep 3; pkill -f "tag lm8dev --hps" ; sleep 2
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 TORCHINDUCTOR_COMPILE_THREADS=8 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY="taskset -c 0-7 tools/memguard.sh .venv-lm/bin/python code/lm/fedlora_dc.py run --stage tune --T 40 --node d"
R="$PY --tag lm8dev --hps 1.0,0.5"
FEDLORA_AMP=fp16 FEDLORA_COMPILE=0 $R --tag lm8dev16 --arms COVER-tr2-clip --worlds X --seeds 148
$R --arms COVER-tr2-clip COVER-clip --worlds X --seeds 130
$R --arms COVER-tr2-clip COVER-clip --worlds X --seeds 140
$R --arms COVER-tr2-clip COVER-clip --worlds H --seeds 148
FEDLORA_AMP=fp16 FEDLORA_COMPILE=0 $R --tag lm8dev16 --arms COVER-clip --worlds X --seeds 148
$R --arms COVER-tr2-clip COVER-clip --worlds X --seeds 143
$R --arms COVER-tr2-clip COVER-clip --worlds X --seeds 131
$PY --tag lm8dev --hps 0.3,0.5 --arms FedNova-clip --worlds X --seeds 130 140
$R --arms COVER-tr2-clip COVER-clip --worlds X --seeds 139
echo "[$(date "+%F %T")] d1 lm8dev2 done"
