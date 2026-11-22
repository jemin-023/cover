#!/bin/sh
# usage: ../../tools/memguard.sh -m 4G ./runjobs.sh JOBFILE OUTFILE [P]     (env WSEED)
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cat "$1" | WSEED=${WSEED:-7200} xargs -P ${3:-10} -L 1 sh -c '../venv/bin/python -W ignore rexp.py "$@" 2>&1' _ > "$2"
echo finished >> "$2"
