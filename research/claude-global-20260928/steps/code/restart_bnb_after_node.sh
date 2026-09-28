#!/bin/bash
# Restart a running bnb2.py (resumable from events.jsonl) right after its current node has been
# logged, so that no node evaluation is lost and no logging burst is interrupted.
# usage: restart_bnb_after_node.sh RUNDIR PID NPAR
RUN=$1; PID=$2; NPAR=${3:-1}
EV=$RUN/events.jsonl
n0=$(wc -l < $EV)
while kill -0 $PID 2>/dev/null; do
  n=$(wc -l < $EV)
  if [ "$n" != "$n0" ]; then
    sleep 20
    n2=$(wc -l < $EV)
    if [ "$n2" == "$n" ]; then break; fi
    n0=$n2
  fi
  sleep 5
done
for c in $(pgrep -P $PID); do kill $c; done
kill $PID 2>/dev/null
sleep 5
echo "RESTART $(date) after $(wc -l < $EV) events" >> log_$(basename $RUN).txt
export KEEP=keep_orbits_v1.pkl
export KLEDDAMAG_SRC=/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/kleddamag/bounds/4.66001/global_src
exec python3 -u bnb2.py $RUN $NPAR >> log_$(basename $RUN).txt 2>&1
