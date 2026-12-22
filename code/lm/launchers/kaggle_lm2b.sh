#!/usr/bin/env bash
# LM2 on Kaggle after the 2026-10-25 protocol deviation (WORKLOG): kaggle_lm2.sh without world H and the sketch
# ablation, which moved to the laptop (laptop_lm2.sh). Resumable: finished jobs are skipped.
# Run from /kaggle/working/iitb:  setsid nohup bash code/lm/launchers/kaggle_lm2b.sh > code/results/lm/kaggle_lm2b.log 2>&1 &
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

block "$(eval_clip X)" "$(eval_ref X)" "$(tune S1)"
block "$(eval_clip S1)" "$(eval_ref S1)" \
      "--stage eval --tune_tag lm2t --tag lm2e --seeds $SEEDS --worlds X --arms COVER-ckpt-clip --hp_arm COVER-clip" \
      "--stage eval --tune_tag lm2t --tag lm2s --seeds 75 76 77 78 79 --worlds X $CLIP --sketch reach"
echo "LM2b ALL DONE $(date)"
