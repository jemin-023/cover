#!/bin/bash
cd /home/Jemin/Projects/iitb/swarm/falsifier
xargs -P 6 -L 1 /home/Jemin/Projects/iitb/swarm/venv/bin/python check_C4_mc.py < $1 2>/dev/null
echo DONE
