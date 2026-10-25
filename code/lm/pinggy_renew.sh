#!/bin/sh
# Keep SSH into the Kaggle box reachable: free Pinggy TCP tunnels expire after 60 min, so open a fresh one every
# RENEW seconds (default 50 min) while the previous one is still alive, and append its address to
# /kaggle/working/pinggy_current.txt (the laptop reads the newest line over the old tunnel). Same command as the
# notebook's tunnel cell; sshd itself is started by that cell. Old tunnels are left to expire on their own.
# Run on the box:  setsid nohup sh code/lm/pinggy_renew.sh > /kaggle/working/pinggy_renew.log 2>&1 &
RENEW=${RENEW:-3000}
OUT=/kaggle/working/pinggy_current.txt
while true; do
  L=/kaggle/working/pinggy_$(date +%s).log
  setsid nohup ssh -p 443 -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -R0:localhost:22 \
      tcp@free.pinggy.io > "$L" 2>&1 < /dev/null &
  A=""
  for i in $(seq 30); do
    A=$(grep -o "tcp://[^ ]*" "$L" | tail -n 1)
    [ -n "$A" ] && break
    sleep 2
  done
  if [ -n "$A" ]; then
    echo "$(date -u +%FT%TZ) $A" >> "$OUT"
    sleep "$RENEW"
  else
    echo "$(date -u +%FT%TZ) no address; retry in 60 s: $(tail -n 2 "$L" | tr '\n' ' ')"
    sleep 60
  fi
done
