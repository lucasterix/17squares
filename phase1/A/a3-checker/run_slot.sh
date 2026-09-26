#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a3-checker
N=/opt/homebrew/bin/node
: > logs/slot.log
for t in rho0.005_L4 rho0.008_L4 rho0.01_L5; do echo "== $t" >> logs/slot.log; nice -n 5 $N --max-old-space-size=8000 slotcheck.mjs $t 100000000000 100000000000 11 >> logs/slot.log 2>&1; echo "EXIT $?" >> logs/slot.log; done
echo ALLDONE >> logs/slot.log
