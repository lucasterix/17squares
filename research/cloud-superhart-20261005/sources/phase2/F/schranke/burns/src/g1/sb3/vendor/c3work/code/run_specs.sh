#!/bin/bash
# run profile_lp.py on a list of spec files with at most $1 parallel jobs
N=$1; shift
for s in "$@"; do
  while [ $(pgrep -fc "profile_lp.py") -ge $N ]; do sleep 5; done
  nohup timeout 7200 python3 -u profile_lp.py $s > log_${s%.json}.txt 2>&1 &
  sleep 2
done
wait
