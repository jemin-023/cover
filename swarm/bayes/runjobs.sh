#!/bin/sh
# usage: ../../tools/memguard.sh -m 4G ./runjobs.sh JOBFILE OUTFILE  -- runs exp1.py per line, 12 in parallel.
# ALWAYS launch through tools/memguard.sh (binding rule, 2026-11-21): whole batch ~1.5 GB at D=16, S<=500.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cat "$1" | BSEED=${BSEED:-6000} xargs -P 12 -L 1 sh -c '../venv/bin/python -W ignore exp1.py "$@" 2>/dev/null' _ > "$2"
echo finished
