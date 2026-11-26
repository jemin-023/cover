#!/bin/bash
# DC dev pilot (NOT confirmatory), d1 share: world H, reference path (fedlora_dc.py on frozen fedlora.py), R=1, A400 bf16.
# Tuning seeds 100-102 only. GPU job limited to 8 CPU threads (cores 0-7); memguard 5G.
cd ~/iitb
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 TORCHINDUCTOR_COMPILE_THREADS=8 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
P="taskset -c 0-7 tools/memguard.sh .venv-lm/bin/python code/lm/fedlora_dc.py run --stage tune --T 40 --tag dcp --node d"
W="${DCP_WORLDS:-H}"
S="--seeds 100 101 102"
# grid (same on every machine; 36 runs per world): baselines, COVER+DC (q 0.4/1.6, correction scale 1/0.5/0.25), COVER+DC+DQ
$P --worlds $W $S --arms COVER-clip EBDFC-k0.4-clip EBDFC-k0.4-s0.5-clip EBDFC-k0.4-dq-tz-clip --hps 1.0,0.5 1.0,0.0
$P --worlds $W $S --arms FedNova-clip EBDFC-k0.4-s0.25-clip EBDFC-k1.6-clip --hps 1.0,0.5
echo "[$(date '+%F %T')] d1 pilot done"
