#!/bin/bash
# Preregistered run, code/results/dq/prereg_dq140.md. Checks the frozen hashes, then runs the JAX sweep (float64).
cd ~/iitb || exit 1
OUT=code/results/dq/conf140; mkdir -p $OUT
declare -A H=([code/kill/dfc_jax.py]=519de5ef1e8f [code/kill/dfc_smallnet.py]=19b64ed9ef1a [code/smallnet.py]=a437cf51b3b8
              [code/harness.py]=4ef2876eb8a4 [code/plan_check.py]=0b465cdf1cc4 [code/chorus.py]=9bdc4cb5bba6)
for f in "${!H[@]}"; do h=$(md5sum $f | cut -c1-12); echo "$h $f" | tee -a $OUT/hashes.txt
  [ "$h" = "${H[$f]}" ] || { echo "HASH MISMATCH $f" | tee -a $OUT/hashes.txt; exit 1; }; done
cd code/kill
JAX_PLATFORMS=cpu DTYPE=float64 ARMS=COVER,COVER-dq,EBDFC-k0.4,EBDFC-k0.4-dq-tz ../../tools/memguard.sh -m 24G \
  ../../.venv/bin/python dfc_jax.py 140 20 ../results/dq/conf140/conf140.json S2 REV S1 O L Q Q0 QS \
  > ../results/dq/conf140/conf140.txt 2>&1
../../.venv/bin/python rules_dq140.py ../results/dq/conf140/conf140.json > ../results/dq/conf140/rules.txt 2>&1
touch ~/iitb/conf140.done
