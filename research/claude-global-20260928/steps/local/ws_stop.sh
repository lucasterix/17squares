#!/bin/bash
# ws_stop.sh: stop the f=8 run completely: runner, queues, tbnb controllers AND all their worker processes
# (with MAX_TASKS_PER_CHILD the workers are 'multiprocessing.spawn' children whose command line does not contain
#  tbnb.py; killing only the controllers leaves them running as orphans).  Dashboard and head tests are not touched.
desc() { for c in $(pgrep -P $1); do echo $c; desc $c; done; }
pkill -f ws_run.sh; pkill -f tbnb_queue_local.sh; sleep 1
ctl=$(pgrep -f "tbnb.py tbnb_f8_")
all="$ctl"; for p in $ctl; do all="$all $(desc $p)"; done
[ -n "$(echo $all)" ] && kill -TERM $all 2>/dev/null
for i in $(seq 30); do alive=0; for p in $all; do kill -0 $p 2>/dev/null && alive=1; done; [ $alive = 0 ] && break; sleep 1; done
for p in $all; do kill -KILL $p 2>/dev/null; done
# orphans of an earlier stop (parent gone): production workers of this venv
pkill -KILL -f "steps/local/.venv/bin/python3 -c from multiprocessing" 2>/dev/null
echo "stopped: $(echo $all | wc -w) processes"
