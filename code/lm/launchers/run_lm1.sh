#!/usr/bin/env bash
# LM1 (pre-registered in WORKLOG, session 2026-10-24 (c)): tune on seeds 100-101, evaluate on fresh seeds 60-69.
# Resumable: each stage skips jobs already in its jsonl. Order: X first (primary), then FedAvg-n, then H and S1.
set -euo pipefail
cd "$(dirname "$0")/../../.."
PY=.venv-lm/bin/python
F=code/lm/fedlora.py
EVAL="--stage eval --tune_tag lm1t --tag lm1e --seeds 60 61 62 63 64 65 66 67 68 69"
$PY $F run --stage tune --tag lm1t --worlds X --arms FedNova COVER top-same
$PY $F run $EVAL --worlds X --arms FedNova COVER top-same --keep_theta
$PY $F run $EVAL --worlds X --arms FedAvg-n --naive_plain
$PY $F run --stage tune --tag lm1t --worlds S1 H --arms FedNova COVER
$PY $F run $EVAL --worlds S1 H --arms FedNova COVER --keep_theta
echo "LM1 ALL DONE"
