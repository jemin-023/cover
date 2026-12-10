#!/bin/bash
# d1 queue (user, 2026-12-04: "finish them all one after another"). Runs after tmux d4smoke ends, in this order:
#  1. D1 (a) LM9: missing FedAvg-n L seed 189 (prereg_lm9, same seed allowed)            ~10 min
#  2. D4: stage-1 gate (research/d4/prereg_d4.md); if PASS, confirmatory 120 runs, seeds 410-429   ~17 h
#  3. D1 (b): SAFE2+PP2 stability (research/d1/prereg_safe2pp2.md), 60 runs, seeds 216-235          ~9 h
# Everything under memguard; resumable (runners skip finished keys). Summary: research/queue_d1_2026-12-04.summary
cd ~/iitb
S=research/queue_d1_2026-12-04.summary
log() { echo "[$(date '+%F %T')] $*" | tee -a "$S"; }
while tmux has-session -t d4smoke 2>/dev/null; do sleep 300; done
log "queue start (d4smoke finished)"
md5sum -c - <<'MD5' || { log "FROZEN FILE MISMATCH - queue aborted"; exit 1; }
e5e4be071253ae2d732dcbc2b375e8f0  code/lm/fedlora.py
58f75c3274d1f036b9f8a2ad42fd00bc  code/lm/fedlora_dc.py
047ac69c5048b6fe4c697c5f7d18bc07  code/lm/dc_arms.py
6253abf89c67b30a3724e94da22a289e  research/d4/fedlora_d4.py
f9524dfd3a6b334491ef974965f141c6  research/d4/prereg_d4.md
82eaee59be64da967298015e26aad247  research/d1/prereg_safe2pp2.md
MD5
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 TORCHINDUCTOR_COMPILE_THREADS=8 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True HF_HUB_OFFLINE=1
PY="taskset -c 0-7 tools/memguard.sh -m 12G .venv-lm/bin/python"
# 1. LM9 missing seed
$PY code/lm/fedlora_dc.py run --T 40 --tag lm9 --node d --worlds L --stage tune --hps 1.0,0.0 --arms FedAvg-n --seeds 189 \
  >> research/queue_lm9_L189.log 2>&1
log "1. LM9 FedAvg-n L 189 exit $?: $(grep -c '"world": "L", "arm": "FedAvg-n"' code/results/lm/lm9_wd0.jsonl) L FedAvg-n rows"
# 2. D4
.venv-lm/bin/python research/d4/analyze_d4.py gate research/d4/results/smoke_d4.jsonl > research/d4/results/smoke_gate.txt 2>&1
G=$?
log "2. D4 stage-1 gate exit $G: $(tail -1 research/d4/results/smoke_gate.txt)"
if [ $G -eq 0 ]; then
  J=""; for s in $(seq 410 429); do for w in X H S1; do J="$J $w:COVER-clip-r8:$s $w:COVER-clip-r4:$s"; done; done
  $PY research/d4/run_smoke.py research/d4/results/conf_d4.jsonl $J >> research/d4/results/conf_d4.log 2>&1
  .venv-lm/bin/python research/d4/analyze_d4.py confirm research/d4/results/conf_d4.jsonl > research/d4/results/conf_d4_analysis.txt 2>&1
  log "2. D4 confirmatory done: $(wc -l < research/d4/results/conf_d4.jsonl) rows; $(tail -1 research/d4/results/conf_d4_analysis.txt)"
else
  log "2. D4 gate failed: confirmatory NOT run (per prereg)"
fi
# 3. SAFE2+PP2
P="$PY code/lm/fedlora_dc.py run --T 40 --tag safe2 --node d --arms COVER-rtr2-r0-clip --seeds $(seq -s ' ' 216 235)"
$P --worlds X --stage eval --tune_tag lm2t --hp_arm COVER-clip >> research/queue_safe2.log 2>&1; log "3. SAFE2 X exit $?"
$P --worlds H --stage eval --tune_tag lm2t --hp_arm COVER-clip >> research/queue_safe2.log 2>&1; log "3. SAFE2 H exit $?"
$P --worlds L --stage tune --hps 1.0,0.5 >> research/queue_safe2.log 2>&1; log "3. SAFE2 L exit $?"
cat code/results/lm/safe2_w*.jsonl > research/d1/safe2_rows.jsonl 2>/dev/null
.venv-lm/bin/python research/d1/analyze_safe2.py research/d1/safe2_rows.jsonl > research/d1/safe2_analysis.txt 2>&1
log "3. SAFE2+PP2 done: $(tail -1 research/d1/safe2_analysis.txt)"
log "QUEUE DONE"
