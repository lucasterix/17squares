#!/bin/bash
# runs the JS pool replay for every exact pool that has no JS output yet (sequential, low priority)
export KLEDDAMAG_SRC=/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/kleddamag/bounds/4.66001/global_src
while true; do
  for p in u*_ucert_pool.json; do
    b=${p%_ucert_pool.json}
    if [ ! -f js_pool_${b}_out.json ] && [ ! -f .jsrun_$b ]; then
      touch .jsrun_$b
      nice -n 10 ./js_pool_check.sh ${b}_ucert.json >> log_jspool_daemon.txt 2>&1
    fi
  done
  sleep 60
done
