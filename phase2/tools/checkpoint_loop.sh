#!/bin/bash
# Phase-2 checkpoints every 5 min. Run ids are read from phase2/RUNS.txt (one per line) on every tick,
# so new workflows can be added without restarting. Stops when phase2/checkpoints/STOP exists (max 48 h).
WS=/Users/lucas/Documents/ChatGPT/maths/17squares-solo
PH=$WS/phase2
for i in $(seq 1 576); do
  [ -f $PH/checkpoints/STOP ] && break
  if [ -s $PH/RUNS.txt ]; then
    /opt/homebrew/bin/python3 $WS/tools/checkpoint.py --out $PH $(grep -v '^#' $PH/RUNS.txt | tr '\n' ' ') > $PH/checkpoints/last_run.log 2>&1
  fi
  sleep 300
done
echo "phase2 checkpoint loop finished $(date)"
