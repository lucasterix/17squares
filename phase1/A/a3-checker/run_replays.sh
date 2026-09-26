#!/bin/bash
# a3: replay all one-sided a2 bootstrap certificates with own bounds (sequential, one process)
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a3-checker
A2=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius
N=/opt/homebrew/bin/node
run() { echo "== $*" >> logs/replays.log; nice -n 5 $N bootreplay.mjs "$@" >> logs/replays.log 2>&1; echo "EXIT $?" >> logs/replays.log; }
: > logs/replays.log
run $A2/bootstrap_eps0_1_d1_100.json
run $A2/bootstrap_eps0_1_d1_125.json
run $A2/bootstrap_eps6741_1000000_d1_200.json
run $A2/bootstrap_eps6741_1000000_d7_1000.json
run $A2/bootstrap_eps6_1000_d1_125.json
run $A2/bootstrap_eps337_100000_d1_100.json
run $A2/bootstrap_eps55_10000_d1_125_hinf101_100.json --hinf 101/100
run $A2/bootstrap_eps3_1000_d1_100_hinf101_100.json --hinf 101/100
# negative controls (must FAIL): relaxed charts, larger radius, inflated Hessians
run $A2/bootstrap_eps0_1_d1_100.json --drop-row strut:8:3:16:1
run $A2/bootstrap_eps0_1_d1_100.json --drop-row strut:3:3:12:1
run $A2/bootstrap_eps0_1_d1_100.json --drop-row shelfmid:6
run $A2/bootstrap_eps0_1_d1_100.json --delta 17/1000 --rcap 17/1000
run $A2/bootstrap_eps6741_1000000_d7_1000.json --delta 1/100 --rcap 1/100
echo ALLDONE >> logs/replays.log
