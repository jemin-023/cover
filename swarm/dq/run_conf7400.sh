#!/bin/bash
# Preregistered run, swarm/dq/prereg_7400.md. Checks the frozen hashes, then runs the 76 jobs (block 7400).
cd ~/iitb || exit 1
declare -A H=([swarm/dq/dqsim.py]=26e946f5ecf9 [swarm/optim/osim.py]=1f5322bf378d [swarm/bayes/bsim.py]=194cb4fc530b
              [swarm/conductor2/qsim.py]=34352684d32c [swarm/robust/rexp.py]=9151d52cc784)
for f in "${!H[@]}"; do h=$(md5sum $f | cut -c1-12); echo "$h $f" | tee -a swarm/dq/out/conf7400_hashes.txt
  [ "$h" = "${H[$f]}" ] || { echo "HASH MISMATCH $f" | tee -a swarm/dq/out/conf7400_hashes.txt; exit 1; }; done
cd swarm/dq
WSEED=7400 ../../tools/memguard.sh -m 12G ./runjobs.sh jobs/conf7400.txt out/conf7400.txt ${P:-30}
../venv/bin/python rules7400.py out/conf7400.txt > out/conf7400_rules.txt 2>&1
touch ~/iitb/conf7400.done
