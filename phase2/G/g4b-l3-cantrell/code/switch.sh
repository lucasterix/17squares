#!/bin/bash
# wait until chain1 reaches the full-word windows step, stop chain1 there, run the primary B&B, then the rest (chain2)
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell
while true; do
  P=$(pgrep -f "code/windows.py C-full")
  if [ -n "$P" ]; then break; fi
  if [ -f runs/chain1.done ]; then break; fi
  sleep 10
done
C=$(pgrep -f "code/run_chain1.sh")
[ -n "$C" ] && kill $C
P=$(pgrep -f "code/windows.py C-full"); [ -n "$P" ] && kill $P
echo "chain1 stopped at $(date)" > runs/chain1.stopped
code/run_bb.sh
code/run_chain2.sh
