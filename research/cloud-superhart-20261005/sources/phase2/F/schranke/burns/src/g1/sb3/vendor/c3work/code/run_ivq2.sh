#!/bin/bash
N=$1; shift
export KLEDDAMAG_SRC=/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/kleddamag/bounds/4.66001/global_src
for s in "$@"; do
  while [ $(pgrep -fc "run_classprofile2.py") -ge $N ]; do sleep 5; done
  nohup timeout 30000 python3 -u run_classprofile2.py $s > log_${s%.json}.txt 2>&1 &
  sleep 2
done
wait
