#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a3-checker
A2=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius
N=/opt/homebrew/bin/node
run() { echo "== $*" >> logs/replays2.log; nice -n 5 $N bootreplay.mjs "$@" >> logs/replays2.log 2>&1; echo "EXIT $?" >> logs/replays2.log; }
: > logs/replays2.log
run $A2/bootstrap_2s_eps6741_1000000_d1_125.json
run $A2/bootstrap_2s_eps6_1000_d1_100.json
run $A2/bootstrap_2s_eps6741_1000000_d1_125.json --widen 1/100
run $A2/bootstrap_2s_eps6_1000_d1_100.json --widen 1/100
# negative controls (must fail)
run $A2/bootstrap_2s_eps6741_1000000_d1_125.json --drop-row strut:8:3:16:1
run $A2/bootstrap_2s_eps6741_1000000_d1_125.json --delta 1/100 --rcap 1/100
echo ALLDONE >> logs/replays2.log
