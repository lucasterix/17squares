#!/bin/sh
# chain.sh (NEW): the remaining work queue of shard const12, run from this directory.
cd "$(dirname "$0")"
PY=/opt/homebrew/bin/python3
C14X_JOB_SECONDS=1500 $PY shard_sched.py jobs_P4.json --procs 2 >> logs/run_P4.log 2>&1
