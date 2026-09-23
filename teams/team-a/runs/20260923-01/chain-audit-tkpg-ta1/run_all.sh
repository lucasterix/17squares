#!/bin/sh
# Replay every exact check of the chain-audit-tkpg-ta1 worker (run from this directory).
set -e
cd "$(dirname "$0")"
for f in check_task1_constants.py check_task2_tokens_gaps.py check_task3_ta1.py \
         check_task4_controls.py check_task5_interfaces.py; do
  /opt/homebrew/bin/python3 -B "$f" | tail -1 | sed "s|^|$f: |"
done
