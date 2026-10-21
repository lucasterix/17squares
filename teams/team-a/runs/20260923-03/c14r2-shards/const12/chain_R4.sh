#!/bin/sh
# chain_R4.sh (run 04): wait for the R4a scheduler, then run R4b (deadline 2400 s per item).
cd "$(dirname "$0")"
PY=/opt/homebrew/bin/python3
while pgrep -f "sched2.py items_R4a.json" >/dev/null; do sleep 20; done
C14X_JOB_SECONDS=2400 $PY sched2.py items_R4b.json --procs 2 >> logs/run_R4b.log 2>&1
