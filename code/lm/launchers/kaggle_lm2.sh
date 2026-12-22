#!/usr/bin/env bash
# LM2 (pre-registered in WORKLOG, session 2026-10-25): report clipping on GPT-2 small, Kaggle 2 x T4, fp16, no
# compile, one worker per GPU (two per GPU is slower). Each block runs both workers in parallel and waits for both;
# a world is evaluated only after both workers finished tuning it. Resumable: finished jobs are skipped.
# Run from /kaggle/working/iitb:  setsid nohup bash code/lm/launchers/kaggle_lm2.sh > code/results/lm/kaggle_lm2.log 2>&1 &
cd "$(dirname "$0")/../../.."
export FEDLORA_AMP=fp16 FEDLORA_COMPILE=0
export PATH=/opt/bin:/usr/local/cuda/bin:$PATH LD_LIBRARY_PATH=/usr/local/nvidia/lib64:/usr/local/cuda/lib64
F=code/lm/fedlora.py
SEEDS="70 71 72 73 74 75 76 77 78 79"
CLIP="--arms FedNova-clip COVER-clip"

block() {          # $1, $2, ...: fedlora argument strings, run in order by each of the two workers
  for g in 0 1; do
    ( export CUDA_VISIBLE_DEVICES=$g
      for a in "$@"; do
        python $F run $a --workers 2 --worker $g --node k || echo "FAILED gpu$g: $a"
      done ) &
    sleep 10
  done
  wait
  echo "BLOCK DONE $(date)"
}

tune() { echo "--stage tune --tag lm2t --worlds $1 $CLIP"; }
eval_clip() { echo "--stage eval --tune_tag lm2t --tag lm2e --seeds $SEEDS --worlds $1 $CLIP"; }
eval_ref() { echo "--stage eval --tune_tag lm1t --tag lm2e --seeds $SEEDS --worlds $1 --arms FedNova"; }

block "$(tune X)"
block "$(eval_clip X)" "$(eval_ref X)" "$(tune S1)"
block "$(eval_clip S1)" "$(eval_ref S1)" "$(tune H)"
block "$(eval_clip H)" "$(eval_ref H)" \
      "--stage eval --tune_tag lm2t --tag lm2e --seeds $SEEDS --worlds X --arms COVER-ckpt-clip --hp_arm COVER-clip" \
      "--stage eval --tune_tag lm2t --tag lm2s --seeds $SEEDS --worlds X $CLIP --sketch reach"
echo "LM2 ALL DONE $(date)"
