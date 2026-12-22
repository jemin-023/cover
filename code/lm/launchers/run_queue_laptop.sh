#!/bin/bash
# LM4 jobs on the laptop (RTX 4050, bf16): see ADDENDUM 1 of code/results/lm/prereg_lm4_lm5.md.
# Queue file code/lm/launchers/lm_queue_laptop.txt: "<tag> <world> <seed> <tune_tag> [extra]". Markers in lm_queue_done_laptop/.
# Same logic as run_queue.sh (d1) plus a per-job timeout, because a laptop run once stalled at 100 % CPU / 0 % GPU.
# Run:  tmux new -d -s lmL "tools/memguard.sh -m 6G bash code/lm/launchers/run_queue_laptop.sh"
cd "$(dirname "$0")/../../.."
export FEDLORA_AMP=bf16 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
Q=code/lm/launchers/lm_queue_laptop.txt; M=lm_queue_done_laptop; LOG=code/results/lm/queue_laptop.log; mkdir -p $M
TMAX=2700                     # s per attempt (a pair takes ~7-15 min)
while true; do
  job=""
  while read -r tag world seed tune extra; do
    [ -z "$tag" ] || [[ "$tag" == \#* ]] && continue
    id="${tag}_${world}_${seed}"
    [ -e "$M/$id.ok" ] || [ -e "$M/$id.failed" ] && continue
    job="$tag $world $seed $tune $extra"; break
  done < $Q
  if [ -z "$job" ]; then echo "$(date) QUEUE EMPTY" >> $LOG; sleep 300; continue; fi
  read -r tag world seed tune extra <<< "$job"; id="${tag}_${world}_${seed}"
  ok=0
  for attempt in 1 2 3; do
    COMP=1; [ $attempt -ge 2 ] && COMP=0
    echo "$(date) START $id attempt $attempt compile=$COMP" >> $LOG
    if FEDLORA_COMPILE=$COMP timeout $TMAX .venv-lm/bin/python code/lm/fedlora.py run --stage eval \
         --arms COVER-clip FedNova-clip --worlds $world --seeds $seed --tag $tag --tune_tag $tune --node L $extra \
         >> $LOG 2>&1; then ok=1; break; fi
    echo "$(date) FAIL $id attempt $attempt" >> $LOG; sleep 30
  done
  if [ $ok = 1 ]; then touch "$M/$id.ok"; echo "$(date) DONE $id" >> $LOG; else touch "$M/$id.failed"; fi
done
