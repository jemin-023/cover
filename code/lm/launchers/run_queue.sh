#!/bin/bash
# Standing GPT-2 job queue on d1. Runs until interrupted (tmux session lmq).
# Queue: ~/iitb/lm_queue.txt, one job per line: "<tag> <world> <seed> <tune_tag> [extra fedlora args]".
# Arms are fixed per line by the ARMS field below unless the extra args contain --arms.
# Markers: ~/iitb/lm_queue_done/<tag>_<world>_<seed>.ok / .failed. Append lines at any time.
cd ~/iitb
export FEDLORA_AMP=bf16 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
Q=lm_queue.txt; M=lm_queue_done; LOG=code/results/lm/queue_d1.log; mkdir -p $M
while pgrep -f "[r]un_lm3.sh" > /dev/null || pgrep -f "[f]edlora.py run" > /dev/null; do sleep 60; done   # wait for LM3 launcher + any job
while true; do
  job=""
  while read -r tag world seed tune extra; do
    [ -z "$tag" ] || [[ "$tag" == \#* ]] && continue
    id="${tag}_${world}_${seed}"
    [ -e "$M/$id.ok" ] || [ -e "$M/$id.failed" ] && continue
    job="$tag $world $seed $tune $extra"; break
  done < $Q
  if [ -z "$job" ]; then sleep 300; continue; fi
  read -r tag world seed tune extra <<< "$job"; id="${tag}_${world}_${seed}"
  arms="--arms COVER-clip FedNova-clip"; [[ "$extra" == *--arms* ]] && arms=""
  ok=0
  for attempt in 1 2 3; do
    COMP=1; [ $attempt -ge 2 ] && COMP=0
    echo "$(date) START $id attempt $attempt compile=$COMP" >> $LOG
    if FEDLORA_COMPILE=$COMP .venv-lm/bin/python code/lm/fedlora.py run --stage eval $arms --worlds $world \
         --seeds $seed --tag $tag --tune_tag $tune --node d $extra >> $LOG 2>&1; then ok=1; break; fi
    echo "$(date) FAIL $id attempt $attempt" >> $LOG; sleep 30
  done
  if [ $ok = 1 ]; then touch "$M/$id.ok"; echo "$(date) DONE $id" >> $LOG; else touch "$M/$id.failed"; fi
done
