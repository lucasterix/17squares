#!/bin/sh
# run verify_jobs.py while pausing the pm tiling process (keeps at most two busy processes)
PMP=$(pgrep -f "o20_tile.py H1H1_pm")
[ -n "$PMP" ] && kill -STOP $PMP
/opt/homebrew/bin/python3 verify_jobs.py "$@"
[ -n "$PMP" ] && kill -CONT $PMP
