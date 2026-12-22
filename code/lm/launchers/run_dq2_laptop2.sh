#!/usr/bin/env bash
# Laptop GPU follow-up to run_dq2_laptop.sh (2026-11-27, exploratory, dev seeds): attacker = data-rich client 0, and a
# third seed (102) for the nslie attackers 3/4 plus the honest uncapped reference.
set -u
cd "$(dirname "$0")/../../.."
while tmux has-session -t =dq2q 2>/dev/null; do sleep 30; done
PY=".venv-lm/bin/python"
RUN="taskset -c 11 tools/memguard.sh -m 3G $PY code/lm/fedlora_dc.py run --stage tune --worlds Q --T 40 --hps 1.0,0.5 --node L"
$RUN --arms EBDFC-k0.4-dq-tz-clip EBDFC-k0.4-dq-tz-cap2-shat-clip --seeds 100 101 --attack nslie:0 --tag dq2att_nslie0
$RUN --arms EBDFC-k0.4-dq-tz-clip --seeds 102 --tag dq2hon
for att in nslie:3 nslie:4; do
  $RUN --arms EBDFC-k0.4-dq-tz-clip EBDFC-k0.4-dq-tz-cap2-shat-clip --seeds 102 --attack $att --tag "dq2att_${att/:/}"
done
echo "QUEUE2 DONE $(date)"
