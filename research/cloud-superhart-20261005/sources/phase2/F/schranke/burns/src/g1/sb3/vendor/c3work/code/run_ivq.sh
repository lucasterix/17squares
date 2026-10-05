#!/bin/bash
# queue run_classprofile.py jobs, at most $1 parallel
N=$1; shift
export KLEDDAMAG_SRC=/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/kleddamag/bounds/4.66001/global_src
for s in "$@"; do
  while [ $(pgrep -fc "run_classprofile.py") -ge $N ]; do sleep 5; done
  nohup timeout 20000 python3 -u run_classprofile.py $s 1/300,1/1500 > log_${s%.json}.txt 2>&1 &
  sleep 2
done
wait
