#!/usr/bin/env bash
# LM1 world S1 on the Kaggle box (2 x T4, fp16 autocast): one arm per GPU, tuning then the 10 confirmatory seeds.
# Both arms run on the same hardware and precision, so S1's paired comparison stays like-for-like.
# Run from /kaggle/working/iitb:  nohup bash code/lm/kaggle_s1.sh > code/results/lm/kaggle_s1.log 2>&1 &
cd "$(dirname "$0")/../.."
export FEDLORA_AMP=fp16
F=code/lm/fedlora.py
SEEDS="60 61 62 63 64 65 66 67 68 69"
for g in 0 1; do
  ARM=$([ $g = 0 ] && echo FedNova || echo COVER)
  ( export CUDA_VISIBLE_DEVICES=$g
    python $F run --stage tune --tag lm1t --worlds S1 --arms $ARM --node k$g &&
    python $F run --stage eval --tune_tag lm1t --tag lm1e --seeds $SEEDS --worlds S1 --arms $ARM --keep_theta --node k$g &&
    echo "KAGGLE GPU$g $ARM DONE" ) &
  sleep 20
done
wait
echo "KAGGLE S1 ALL DONE"
