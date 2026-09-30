#!/bin/bash
# (re)start all cloud processes after a container restart; skips if tbnb runs are alive
cd /tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/charge
if ps -eo args | grep -v grep | grep -q "python3 -u tbnb.py"; then echo "already running"; exit 0; fi
export KLEDDAMAG_SRC=$PWD/../kleddamag/bounds/4.66001/global_src LP_SOLVER=simplex CHECK_SAFETY=1e-5 COARSE_FAR=100
nohup nice -n 8 ./tbnb_queue.sh 1 6:4 6:3 6:2 6:1 6:0 >/dev/null 2>&1 &
nohup nice -n 8 ./tbnb_queue.sh 1 9:3 9:2 9:1 9:0 10:0 8:0 >/dev/null 2>&1 &
nohup nice -n 8 ./tbnb_queue.sh 1 11:3 11:2 11:1 11:0 >/dev/null 2>&1 &
nohup nice -n 8 python3 -u tbnb.py tbnb_f9_c4 1 >> log_tbnb_f9_c4.txt 2>&1 &
nohup ./cert_loop2.sh >/dev/null 2>&1 &
nohup ./sync_loop.sh >/dev/null 2>&1 &
nohup bash -c 'export JS_RUN=0; while true; do ./import_local.sh >> log_import_local.txt 2>&1; sleep 1800; done' >/dev/null 2>&1 &
echo "$(date -u +%H:%M) start_all" >> log_start_all.txt
