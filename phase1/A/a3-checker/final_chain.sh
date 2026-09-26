#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a3-checker
for i in $(seq 1 600); do
  grep -q ALLDONE logs/slot.log 2>/dev/null && grep -q ALLDONE logs/break5_sep.log 2>/dev/null && break; sleep 3; done
./run_all.sh
