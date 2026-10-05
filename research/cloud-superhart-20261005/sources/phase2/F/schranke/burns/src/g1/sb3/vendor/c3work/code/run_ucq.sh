#!/bin/bash
# usage: run_ucq.sh N queuefile   (lines: f corners sides) -> run_untied_cert2.py (N = max parallel jobs)
N=$1; Q=$2
export KEEP=keep_orbits_v1.pkl
export KLEDDAMAG_SRC=/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/kleddamag/bounds/4.66001/global_src
while read f cs sd; do
  while [ $(ps -eo args | grep -c "^python3 -u run_untied_cert2.py") -ge $N ]; do sleep 10; done
  tag=$(echo "${f}_${cs}_${sd}" | tr ',' '_')
  nohup timeout 30000 python3 -u run_untied_cert2.py $f "$cs" $sd > log_uc_${tag}.txt 2>&1 &
  sleep 3
done < $Q
wait
