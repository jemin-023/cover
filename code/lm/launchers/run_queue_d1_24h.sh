#!/usr/bin/env bash
# d1 unattended queue, written 2026-11-24. Spec and decision rules: code/results/lm/prereg_lm6.md (committed before launch).
#   A  engine statistical check (run_fast.py, X, seeds 80-99, both arms, T=40)
#   B  LM6: T=120, COVER-clip vs FedNova-clip, X seeds 110-121, then H seeds 110-117 (frozen fedlora.py, pairs per seed)
#   C  D2 separability extension (exploratory)
# Resumable: fedlora.py and run_fast.py skip finished (world, arm, seed, hp) keys, so re-running this script is safe.
# Start:  cd ~/iitb && tmux new -d -s d1q 'bash code/lm/launchers/run_queue_d1_24h.sh > queue_d1_24h.log 2>&1'
cd "$HOME/iitb" || exit 1
PY=.venv-lm/bin/python
stamp() { echo "[$(date '+%F %T')] $*"; }

while tmux has-session -t prof1 2>/dev/null; do sleep 15; done       # let the profile batch finish first
stamp "queue start"

stamp "PART A: engine statistical check"
FEDLORA_COMPILE=0 $PY code/lm/run_fast.py --worlds X --arms COVER-clip FedNova-clip \
    --seeds 80 81 82 83 84 85 86 87 88 89 90 91 92 93 94 95 96 97 98 99 --R 2 --tag lmf_check --tune_tag lm2t --node f \
    || stamp "PART A exited non-zero (continuing)"

stamp "PART B: LM6"
run_pair() {   # world seed
    for attempt in 1 2; do
        if [ "$attempt" = 1 ]; then export FEDLORA_COMPILE=1; else export FEDLORA_COMPILE=0; fi
        $PY code/lm/fedlora.py run --stage eval --arms COVER-clip FedNova-clip --worlds "$1" --seeds "$2" \
            --T 120 --tag lm6 --tune_tag lm2t --node d && return 0
        stamp "LM6 $1 seed $2 attempt $attempt FAILED"
    done
    return 1
}
for s in 110 111 112 113 114 115 116 117 118 119 120 121; do stamp "LM6 X seed $s"; run_pair X $s; done
for s in 110 111 112 113 114 115 116 117; do stamp "LM6 H seed $s"; run_pair H $s; done

stamp "PART C: D2 separability extension (exploratory)"
R=code/results/lm
for s in 60 61 62 63 64 65 66 67 68 69; do
    for w in X H; do
        $PY code/lm/separability.py --seed $s --world $w || stamp "sep start $w $s failed"
        for a in COVER FedNova; do
            f=$R/theta_lm1e_${w}_${a}_${s}.npz
            [ -f "$f" ] && { $PY code/lm/separability.py --seed $s --world $w --theta "$f" || stamp "sep $w $a $s failed"; }
        done
    done
done
stamp "queue done"
