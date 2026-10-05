#!/bin/bash
# periodic exact verification (and sampled JS replay) of the leaves of all tied B&B runs
export KLEDDAMAG_SRC=/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/kleddamag/bounds/4.66001/global_src
export JS_SAMPLE=0.25
cd /tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/charge
while true; do
  for d in tbnb_3333 tbnb_f*_c*; do
    [ -f $d/events.jsonl ] || continue
    nice -n 8 python3 -u tbnb_certify.py $d --partial --verify --js >> log_cert_$d.txt 2>&1
  done
  sleep 3600
done
