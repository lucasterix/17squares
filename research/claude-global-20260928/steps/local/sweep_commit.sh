#!/bin/bash
# sweep_commit.sh SWEEPDIR: stop the f=8 run, prune the heads that close (sweep_apply.py), commit, restart the run
L=/home/lucas/s17/17squares/research/claude-global-20260928/steps/local
cd $L; . .venv/bin/activate
python3 sweep_apply.py $1 --dry | grep -q "would prune" || { echo "nothing to prune"; python3 sweep_apply.py $1 >/dev/null; exit 0; }
pkill -f ws_run.sh; pkill -f tbnb_queue_local.sh; sleep 1; pkill -TERM -f "tbnb.py tbnb_f8_"
for i in $(seq 30); do pgrep -f "tbnb.py tbnb_f8_" >/dev/null || break; sleep 1; done
python3 sweep_apply.py $1
git add -- tbnb_f8_c*/events.jsonl sweep_log.jsonl
git commit -q -m "ws: Kopf-Sweep $(basename $1): schließbare Köpfe gestutzt" && git push -q origin local-results-ws
export NP=${NP:-4}
( echo 300 > /proc/self/oom_score_adj; exec setsid nohup ./ws_run.sh >> ws_wrapper.log 2>&1 < /dev/null ) &
sleep 5; pgrep -fc "tbnb.py tbnb_f8_c"
