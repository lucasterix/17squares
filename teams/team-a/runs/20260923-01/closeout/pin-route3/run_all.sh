#!/bin/bash
# Sequential sharded replay of every Route III task file; each invocation is capped at 1500 s by perl alarm
# (the driver itself pauses at --alarm 1400 and checkpoints per task). Run from anywhere.
# Usage: bash run_all.sh [DIRS...]   (default: r1_jb r0_jb ctl_r0_nojb)
HERE=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3
CERT=../../core-plus-x/cert2
PY=/opt/homebrew/bin/python3
PROCS=${PROCS:-5}
cd "$HERE" || exit 9
mkdir -p out/ckpt out/logs
DIRS="$@"; [ -z "$DIRS" ] && DIRS="r1_jb r0_jb ctl_r0_nojb"
for d in $DIRS; do
  for f in $(ls $CERT/$d | grep '^tasks_' | sort); do
    ck=out/ckpt/${d}__${f}
    while true; do
      cmd="$PY pin_replay.py $CERT/$d $f $ck --procs $PROCS --alarm 1400"
      t0=$(date +%s)
      perl -e 'alarm shift; exec @ARGV' 1500 $cmd > out/logs/${d}__${f%.jsonl}.last 2>&1
      ec=$?
      t1=$(date +%s)
      echo "{\"dir\": \"$d\", \"file\": \"$f\", \"command\": \"$cmd\", \"exit\": $ec, \"wall_s\": $((t1-t0)), \"end\": \"$(date -u +%FT%TZ)\"}" >> out/runlog.jsonl
      cat out/logs/${d}__${f%.jsonl}.last >> out/logs/${d}__${f%.jsonl}.log
      if [ $ec -ne 2 ] && [ $ec -ne 142 ]; then break; fi
    done
  done
done
echo RUN_ALL_FINISHED >> out/runlog.jsonl
