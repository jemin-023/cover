#!/usr/bin/env bash
# LM1 remaining stages on the Kaggle box (2 x T4, fp16 autocast, no torch.compile): one arm per GPU, so each world's
# paired comparison runs on identical hardware and precision. Resumable (skips jobs already in the jsonl files).
#   GPU0: FedNova  S1 tune+eval, H tune+eval, then X FedAvg-n (naive reference, seeds not yet done)
#   GPU1: COVER    S1 tune+eval, H tune+eval, then X FedNova+COVER seed 60 on T4 (tag xhw: cross-hardware check)
# Run from /kaggle/working/iitb:  setsid nohup bash code/lm/launchers/kaggle_s1.sh > code/results/lm/kaggle.log 2>&1 &
cd "$(dirname "$0")/../../.."
export FEDLORA_AMP=fp16 FEDLORA_COMPILE=0
export PATH=/opt/bin:/usr/local/cuda/bin:$PATH LD_LIBRARY_PATH=/usr/local/nvidia/lib64:/usr/local/cuda/lib64   # sshd drops the kernel's env
F=code/lm/fedlora.py
EVAL="--stage eval --tune_tag lm1t --tag lm1e --seeds 60 61 62 63 64 65 66 67 68 69"
for g in 0 1; do
  ARM=$([ $g = 0 ] && echo FedNova || echo COVER)
  ( export CUDA_VISIBLE_DEVICES=$g
    for W in S1 H; do
      python $F run --stage tune --tag lm1t --worlds $W --arms $ARM --node k$g || exit 1
      python $F run $EVAL --worlds $W --arms $ARM --keep_theta --node k$g || exit 1
    done
    if [ $g = 0 ]; then
      python $F run $EVAL --worlds X --arms FedAvg-n --naive_plain --node k$g
    else
      python $F run --stage eval --tune_tag lm1t --tag xhw --seeds 60 --worlds X --arms FedNova COVER --node k$g
    fi
    echo "KAGGLE GPU$g $ARM DONE" ) &
  sleep 20
done
wait
echo "KAGGLE ALL DONE"
