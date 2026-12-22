#!/usr/bin/env bash
# LM2 world H and the sketch ablation on the laptop GPU (RTX 4050, bf16 autocast, torch.compile): moved off Kaggle to
# finish sooner (WORKLOG, LM2 protocol deviation, 2026-10-25). Same arms, seeds and criteria; every arm of each
# comparison runs here. One worker (two on this GPU are slower). Resumable: finished jobs are skipped.
# Run from the project root:  setsid nohup bash code/lm/launchers/laptop_lm2.sh > code/results/lm/laptop_lm2.log 2>&1 &
cd "$(dirname "$0")/../../.."
P=.venv-lm/bin/python
F=code/lm/fedlora.py
SEEDS="70 71 72 73 74 75 76 77 78 79"
CLIP="--arms FedNova-clip COVER-clip"
run() { $P $F run "$@" --node L || echo "FAILED: $*"; }

run --stage tune --tag lm2t --worlds H $CLIP
run --stage eval --tune_tag lm2t --tag lm2e --seeds $SEEDS --worlds H $CLIP
run --stage eval --tune_tag lm1t --tag lm2e --seeds $SEEDS --worlds H --arms FedNova
run --stage eval --tune_tag lm2t --tag lm2s --seeds $SEEDS --worlds X $CLIP --sketch reach
echo "LAPTOP LM2 DONE $(date)"
