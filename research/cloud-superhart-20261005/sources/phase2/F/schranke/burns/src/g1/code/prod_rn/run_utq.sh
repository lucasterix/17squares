#!/bin/bash
# usage: run_utq.sh N queuefile   (lines: f corners sides)
N=$1; Q=$2
export KEEP=keep_orbits_v1.pkl
while read f cs sd; do
  [ "$cs" = "-" ] && cs=""
  while [ $(pgrep -fc "run_untied_pattern.py") -ge $N ]; do sleep 10; done
  tag=$(echo "${f}_${cs:-none}_${sd}" | tr ',' '_')
  nohup timeout 14400 python3 -u run_untied_pattern.py $f "$cs" $sd > log_utq_${tag}.txt 2>&1 &
  sleep 3
done < $Q
wait
