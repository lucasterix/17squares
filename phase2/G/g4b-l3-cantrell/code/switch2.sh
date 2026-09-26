#!/bin/bash
# pause chain1 (NLPs), run the arch production + checks, resume chain1, stop it before the full-word windows, run chain2
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell
C1=$(pgrep -f "code/run_chain1.sh"); N1=$(pgrep -f "code/nlp.py")
kill -STOP $N1 $C1 2>/dev/null
echo "chain1 paused at $(date): $C1 $N1" > runs/chain1.paused
code/run_bb.sh
kill -CONT $C1 $N1 2>/dev/null
echo "chain1 resumed at $(date)" >> runs/chain1.paused
while true; do
  P=$(pgrep -f "code/windows.py C-full")
  if [ -n "$P" ]; then break; fi
  if [ -f runs/chain1.done ]; then break; fi
  sleep 10
done
C=$(pgrep -f "code/run_chain1.sh"); [ -n "$C" ] && kill $C
P=$(pgrep -f "code/windows.py C-full"); [ -n "$P" ] && kill $P
echo "chain1 stopped at $(date)" > runs/chain1.stopped
code/run_chain2.sh
