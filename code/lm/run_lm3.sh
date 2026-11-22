#!/bin/bash
# LM3 overnight launcher on d1 (prereg code/results/lm/prereg_lm3.md). Resumable: fedlora skips finished jobs.
cd ~/iitb
export FEDLORA_AMP=bf16 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
END=$(( $(date +%s) + 45000 ))          # 12.5 h cap
LOG=code/results/lm/lm3_d1.log
for sd in $(seq 80 99); do
  for attempt in 1 2 3; do
    [ $(date +%s) -ge $END ] && { echo "$(date) time cap reached" >> $LOG; exit 0; }
    COMP=1; [ $attempt -ge 2 ] && COMP=0
    echo "$(date) seed $sd attempt $attempt compile=$COMP" >> $LOG
    FEDLORA_COMPILE=$COMP .venv-lm/bin/python code/lm/fedlora.py run --stage eval --arms COVER-clip FedNova-clip \
      --worlds X --seeds $sd --tag lm3 --tune_tag lm2t --node d >> $LOG 2>&1 && break
    echo "$(date) seed $sd attempt $attempt FAILED (exit $?)" >> $LOG; sleep 30
  done
done
echo "$(date) all seeds done" >> $LOG
