#!/usr/bin/env bash
# LM1 on the Kaggle box, revised split (world H moved to the laptop, which also ran X): one arm per T4, fp16, no compile.
#   GPU0: [wait for the running S1 FedNova tuning] S1 FedNova eval, then X FedAvg-n seeds 61-65
#   GPU1: [wait for the running S1 COVER tuning]   S1 COVER eval, then X FedAvg-n seeds 66-69, then the T4 check (xhw)
# Usage (from /kaggle/working/iitb): setsid nohup bash code/lm/launchers/kaggle_b.sh PID0 PID1 >> code/results/lm/kaggle.log 2>&1 &
cd "$(dirname "$0")/../../.."
export FEDLORA_AMP=fp16 FEDLORA_COMPILE=0
export PATH=/opt/bin:/usr/local/cuda/bin:$PATH LD_LIBRARY_PATH=/usr/local/nvidia/lib64:/usr/local/cuda/lib64
F=code/lm/fedlora.py
EVAL="--stage eval --tune_tag lm1t --tag lm1e"
PIDS=("$1" "$2")
for g in 0 1; do
  ARM=$([ $g = 0 ] && echo FedNova || echo COVER)
  ( export CUDA_VISIBLE_DEVICES=$g
    while kill -0 "${PIDS[$g]}" 2>/dev/null; do sleep 10; done
    python $F run --stage tune --tag lm1t --worlds S1 --arms $ARM --node k$g || exit 1        # finish tuning if cut
    python $F run $EVAL --seeds 60 61 62 63 64 65 66 67 68 69 --worlds S1 --arms $ARM --keep_theta --node k$g || exit 1
    if [ $g = 0 ]; then
      python $F run $EVAL --seeds 61 62 63 64 65 --worlds X --arms FedAvg-n --naive_plain --node k$g
    else
      python $F run $EVAL --seeds 66 67 68 69 --worlds X --arms FedAvg-n --naive_plain --node k$g
      python $F run --stage eval --tune_tag lm1t --tag xhw --seeds 60 --worlds X --arms FedNova COVER --node k$g
    fi
    echo "KAGGLE GPU$g $ARM DONE" ) &
  sleep 5
done
wait
echo "KAGGLE ALL DONE"
