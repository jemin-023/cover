#!/bin/sh
# usage: ../../tools/memguard.sh -m 4G ./runfresh.sh  -- robustness BAW_10 (seed 6000) and fresh-seed base (6100)
# concurrently (6 + 12 workers, ~2 GB total)
cd "$(dirname "$0")"
./runjobs.sh jobs7.txt exp1_baw_rob.out &
BSEED=6100 ./runjobs.sh jobs8.txt exp1_fresh6100.out
wait
