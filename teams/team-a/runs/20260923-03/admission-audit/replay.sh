#!/bin/sh
# Replay of the admission audit (Team A 20260923-03). Run from this directory:
#   sh replay.sh
# Expected: every step prints its PASS/OK summary and the script ends with "REPLAY OK".
set -e
export PYTHONDONTWRITEBYTECODE=1
PY=/opt/homebrew/bin/python3
$PY check_reference.py
$PY selftest_admit.py
$PY make_controls.py
$PY run_controls.py > run_controls.log
tail -n 1 run_controls.log
$PY compare_producer_sturm.py
echo "REPLAY OK"
