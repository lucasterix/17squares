#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a3-checker
for i in $(seq 1 400); do grep -q ALLDONE logs/break3.log && break; sleep 3; done
./run_break4.sh
