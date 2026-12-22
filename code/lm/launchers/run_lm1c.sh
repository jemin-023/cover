#!/usr/bin/env bash
# LM1 world H on the laptop (RTX 4050, bf16, torch.compile: the platform that ran world X). Resumable.
set -euo pipefail
cd "$(dirname "$0")/../../.."
PY=.venv-lm/bin/python
F=code/lm/fedlora.py
$PY $F run --stage tune --tag lm1t --worlds H --arms FedNova COVER
$PY $F run --stage eval --tune_tag lm1t --tag lm1e --seeds 60 61 62 63 64 65 66 67 68 69 --worlds H --arms FedNova COVER --keep_theta
echo "LAPTOP H DONE"
