#!/usr/bin/env bash
# LM2 contingency (WORKLOG deviation note, 2026-10-25 18:50): the Kaggle session became unreachable at 18:26, so its
# remaining work runs on the laptop after laptop_lm2b.sh. Separate tags (lm2tL, lm2eL) keep these runs apart from the
# Kaggle files of the same arms; precedence between the two is fixed in WORKLOG. Order: S1 (primary M4), the rest of
# the sketch ablation, then the checkpointed arm with its own laptop comparator. Resumable.
cd "$(dirname "$0")/../../.."
P=.venv-lm/bin/python
F=code/lm/fedlora.py
SEEDS="70 71 72 73 74 75 76 77 78 79"
CLIP="--arms FedNova-clip COVER-clip"
run() { $P $F run "$@" --node L || echo "FAILED: $*"; }

run --stage tune --tag lm2tL --worlds S1 $CLIP
run --stage eval --tune_tag lm2tL --tag lm2eL --seeds $SEEDS --worlds S1 $CLIP
run --stage eval --tune_tag lm1t --tag lm2eL --seeds $SEEDS --worlds S1 --arms FedNova
run --stage eval --tune_tag lm2t --tag lm2s --seeds 75 76 77 78 79 --worlds X $CLIP --sketch reach
run --stage eval --tune_tag lm2t --tag lm2eL --seeds $SEEDS --worlds X --arms COVER-ckpt-clip --hp_arm COVER-clip
run --stage eval --tune_tag lm2t --tag lm2eL --seeds $SEEDS --worlds X --arms FedNova-clip
echo "LAPTOP LM2c DONE $(date)"
