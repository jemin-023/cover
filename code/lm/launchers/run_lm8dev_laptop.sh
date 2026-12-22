#!/bin/bash
# LM8 dev (exploratory; LM7 seeds, already used -> diagnosis/dev only): server trust region for COVER-clip.
cd ~/Projects/iitb
export OMP_NUM_THREADS=1
PY="taskset -c 11 tools/memguard.sh -m 3G .venv-lm/bin/python"
R="$PY code/lm/fedlora_dc.py run --stage tune --T 40 --node L --tag lm8dev"
$PY code/lm/check_lm8.py /tmp/claude-1000/-home-Jemin-Projects-iitb/3e7c7747-4a65-4302-b07e-a34edcfc5c0b/scratchpad/dc_arms_old.py 5
$R --arms COVER-tr2-clip --hps 1.0,0.5 --worlds X --seeds 148 144 147
$R --arms COVER-tr2-clip --hps 1.0,0.5 --worlds H --seeds 148
$R --arms COVER-tr2-clip --hps 1.0,0.5 --worlds X --seeds 130 131 140
$R --arms COVER-clip --hps 1.0,0.5 --worlds X --seeds 147 130 131 140
$R --arms COVER-clip --hps 1.0,0.5 --worlds H --seeds 148
$R --arms COVER-tr1.5-clip --hps 1.0,0.5 --worlds X --seeds 148 144 147 130 131 140
$R --arms COVER-tr1.5-clip --hps 1.0,0.5 --worlds H --seeds 148
FEDLORA_AMP=fp16 FEDLORA_COMPILE=0 $PY code/lm/fedlora_dc.py run --stage tune --T 40 --node L --tag lm8dev16 --arms COVER-tr2-clip COVER-clip --hps 1.0,0.5 --worlds X --seeds 148
$R --arms COVER-clip --hps 1.0,0.0 --worlds X --seeds 148 144
$R --arms FedNova-clip --hps 0.3,0.5 --worlds X --seeds 130 131 140
echo "[$(date '+%F %T')] lm8dev done"
