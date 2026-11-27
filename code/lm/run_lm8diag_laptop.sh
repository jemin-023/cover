#!/bin/bash
# LM8 stability diagnostic (exploratory, used LM7 seeds): instrumented COVER-clip runs, bad seed 148 vs normal seed 130.
cd ~/Projects/iitb
export OMP_NUM_THREADS=1
G="taskset -c 11 tools/memguard.sh -m 3G .venv-lm/bin/python code/lm/diag_lm8.py --dense"
$G --arm COVER-clip --world X --seed 148 --hp 1.0,0.5 --tag X148
$G --arm COVER-clip --world X --seed 130 --hp 1.0,0.5 --tag X130
echo "[$(date '+%F %T')] diag done"
