#!/bin/bash
# queue.sh - unattended, power-cut-safe d1 GPT-2 queue (2026-12-11). Run by systemd user unit iitb-d1queue.service.
# Jobs and their order: code/lm/d1queue/jobs.py. Each job runs under tools/memguard.sh -m 12G with a timeout; a crashed
# job is logged and retried once after all others; rows are fsynced after every run; a restart resumes from the rows.
# Cancel cleanly: touch ~/iitb/queue_d1/STOP (stops between jobs) or systemctl --user stop iitb-d1queue (kills the job now).
cd "$HOME/iitb" || exit 1
export QRES="${QRES:-$HOME/iitb/code/results/lm/d1queue_2026-12-11}"
export QPY="$HOME/iitb/.venv-lm/bin/python"
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 TORCHINDUCTOR_COMPILE_THREADS=8 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export FEDLORA_AMP=bf16 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONUNBUFFERED=1
STOPF="$HOME/iitb/queue_d1/STOP"
mkdir -p "$QRES/logs" "$HOME/iitb/queue_d1"
LOG="$QRES/queue.log"; GPU="$QRES/gpu.log"
J="$QPY code/lm/d1queue/jobs.py"
log() { echo "[$(date '+%F %T %Z')] $*" | tee -a "$LOG"; }
gpu() { { echo "== $(date '+%F %T') $*"; nvidia-smi --query-gpu=name,temperature.gpu,power.draw,memory.used,memory.total,utilization.gpu --format=csv,noheader; nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader; } >> "$GPU" 2>&1; }
child=""
trap 'log "SIGTERM: stopping job pid $child"; [ -n "$child" ] && kill -TERM "$child" 2>/dev/null; wait "$child" 2>/dev/null; exit 0' TERM INT
( while true; do sleep 600; gpu periodic; done ) & ticker=$!
trap 'kill $ticker 2>/dev/null' EXIT
md5sum -c - <<'MD5' >> "$LOG" 2>&1 || { log "frozen code mismatch: refusing to run"; exit 1; }
e5e4be071253ae2d732dcbc2b375e8f0  code/lm/fedlora.py
58f75c3274d1f036b9f8a2ad42fd00bc  code/lm/fedlora_dc.py
047ac69c5048b6fe4c697c5f7d18bc07  code/lm/dc_arms.py
MD5
log "queue start (pid $$, host $(hostname))"
for i in $(seq 60); do nvidia-smi > /dev/null 2>&1 && break; log "waiting for the GPU driver ($i)"; sleep 10; done
while true; do
  if [ -f "$STOPF" ]; then log "STOP file found: exiting cleanly"; exit 0; fi
  $J fsync >> "$LOG" 2>&1
  nxt=$($J next) || { log "queue finished: no job left (see jobs.py status)"; $J status >> "$LOG"; exit 0; }
  id=$(cut -f1 <<< "$nxt"); to=$(cut -f2 <<< "$nxt"); cmd=$(cut -f3- <<< "$nxt")
  log "START $id (timeout ${to}s)"; gpu "start $id"
  t0=$(date +%s)
  timeout --signal=TERM --kill-after=60 "$to" tools/memguard.sh -m 12G $cmd >> "$QRES/logs/$id.log" 2>&1 &
  child=$!
  wait "$child"; rc=$?; child=""
  dt=$(( $(date +%s) - t0 ))
  $J fsync >> "$LOG" 2>&1
  gpu "end $id rc $rc"
  if [ "$rc" -eq 0 ] && ! $J status | grep -q "^$id .*pending"; then
    log "DONE $id rc 0 ${dt}s"
  else
    log "FAIL $id rc $rc ${dt}s (log logs/$id.log); recorded, retried once after the other jobs"
    $J fail "$id"
    sleep 30
  fi
done
