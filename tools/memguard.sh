#!/usr/bin/env bash
# memguard.sh — run a command (and every child it spawns, e.g. xargs -P workers) inside a memory-capped
# systemd user scope, so a runaway job is OOM-killed inside the scope instead of freezing the laptop
# (14 GB RAM, no swap).  Usage:  tools/memguard.sh [-m 5G] <command> [args...]
# Default cap: 5G for the whole job group. Swap disabled for the scope. Low CPU/IO priority.
set -euo pipefail
CAP=5G
if [[ "${1:-}" == "-m" ]]; then CAP="$2"; shift 2; fi
[[ $# -gt 0 ]] || { echo "usage: $0 [-m CAP] command..." >&2; exit 2; }
# refuse to start if the system is already low on memory
avail_kb=$(awk '/MemAvailable/ {print $2}' /proc/meminfo)
if (( avail_kb < 2000000 )); then
  echo "memguard: only $((avail_kb/1024)) MiB available; refusing to start" >&2; exit 3
fi
exec systemd-run --user --scope --quiet -p MemoryMax="$CAP" -p MemorySwapMax=0 -p MemoryHigh="$CAP" \
     nice -n 10 ionice -c3 "$@"
