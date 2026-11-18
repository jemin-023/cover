#!/bin/bash
# falsifier C.4 MC sweep; seeds 2001.. ; output appended to check_C4_mc.jsonl
cd /home/Jemin/Projects/iitb/swarm/falsifier
PY=/home/Jemin/Projects/iitb/swarm/venv/bin/python
seed=2001
for inst in X ADV3; do
 for g in "0.3 0.5" "1.0 0.0" "1.0 0.5" "0.1 0.9"; do
  for arm in COVER top FedVARP-COVER; do $PY check_C4_mc.py $inst $arm $g 200000 $seed 1; seed=$((seed+1)); done
  for gam in 0.25 0.5 1.0; do $PY check_C4_mc.py $inst PP $g 200000 $seed 1 $gam 1.0; seed=$((seed+1)); done
 done
done
# side: exact M0 (true local SGD) at the tuned setting
for inst in X ADV3; do
  for arm in COVER top FedVARP-COVER; do $PY check_C4_mc.py $inst $arm 0.3 0.5 200000 $seed 0; seed=$((seed+1)); done
  for gam in 0.25 0.5 1.0; do $PY check_C4_mc.py $inst PP 0.3 0.5 200000 $seed 0 $gam 1.0; seed=$((seed+1)); done
done
echo DONE
