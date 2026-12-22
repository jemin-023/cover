#!/usr/bin/env bash
# Laptop RTX 4050 queue for direction #2 on GPT-2 (2026-11-27), resumable (fedlora_dc skips done keys per tag).
# 1) dcpL pilot (dev, NOT confirmatory): world Q, seeds 100-102, T=40, hp 1.0,0.5, the capped DQ arms.
# 2) exploratory attack check (dev seeds 100-101): world Q, self-report attackers nslie/nlie on clients 3 and 4, uncapped
#    vs capped DQ; plus the honest uncapped DQ arm at the same hp (tag dq2hon) as the reference.
set -u
cd "$(dirname "$0")/../../.."
PY=".venv-lm/bin/python"
RUN="taskset -c 11 tools/memguard.sh -m 3G $PY code/lm/fedlora_dc.py run --stage tune --worlds Q --T 40 --hps 1.0,0.5 --node L"
$RUN --arms EBDFC-k0.4-dq-tz-cap2-shat-clip COVER-dq-tz-cap2-shat-clip --seeds 100 101 102 --tag dcpL
$RUN --arms EBDFC-k0.4-dq-tz-clip --seeds 100 101 --tag dq2hon
for att in nslie:3 nslie:4 nlie:3 nlie:4; do
  $RUN --arms EBDFC-k0.4-dq-tz-clip EBDFC-k0.4-dq-tz-cap2-shat-clip --seeds 100 101 --attack $att --tag "dq2att_${att/:/}"
done
echo "QUEUE DONE $(date)"
