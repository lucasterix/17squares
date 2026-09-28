#!/bin/bash
# Run tied B&B families (f,c) one after another: tbnb_queue.sh NPAR f:c [f:c ...]
export LP_SOLVER=simplex CHECK_SAFETY=1e-5
export KLEDDAMAG_SRC=/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/kleddamag/bounds/4.66001/global_src
NPAR=$1; shift
for fc in "$@"; do
  f=${fc%:*}; c=${fc#*:}; d=tbnb_f${f}_c${c}
  [ -f $d/root.json ] || python3 make_tied_roots.py $f $c $d
  echo "$(date +%H:%M) START $d" >> log_tbnb_queue.txt
  python3 -u tbnb.py $d $NPAR >> log_$d.txt 2>&1
  echo "$(date +%H:%M) END $d $(tail -1 log_$d.txt)" >> log_tbnb_queue.txt
done
