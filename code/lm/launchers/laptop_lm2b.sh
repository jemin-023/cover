#!/usr/bin/env bash
# LM2 laptop share after the seed split of the sketch ablation (WORKLOG deviation note, amended 2026-10-25): world H
# as in laptop_lm2.sh, then the sketch ablation for seeds 70-74 only (75-79 run on Kaggle, kaggle_lm2b.sh). Each
# seed's two arms run on one platform. Resumable: finished jobs are skipped.
cd "$(dirname "$0")/../../.."
P=.venv-lm/bin/python
F=code/lm/fedlora.py
SEEDS="70 71 72 73 74 75 76 77 78 79"
CLIP="--arms FedNova-clip COVER-clip"
run() { $P $F run "$@" --node L || echo "FAILED: $*"; }

run --stage tune --tag lm2t --worlds H $CLIP
run --stage eval --tune_tag lm2t --tag lm2e --seeds $SEEDS --worlds H $CLIP
run --stage eval --tune_tag lm1t --tag lm2e --seeds $SEEDS --worlds H --arms FedNova
run --stage eval --tune_tag lm2t --tag lm2s --seeds 70 71 72 73 74 --worlds X $CLIP --sketch reach
echo "LAPTOP LM2 DONE $(date)"
