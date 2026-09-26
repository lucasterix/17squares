#!/bin/zsh
# wait (<= 460 s) until a new END line appears in runq.log, then print a compact tail
L=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s23-estimates/logs/runq.log
n0=$(grep -c "END" $L)
until [ $SECONDS -gt 460 ] || [ $(grep -c "END" $L) -gt $n0 ]; do sleep 10; done
date +%T; grep -E "DONE|ERROR|!!|pass=" $L | tail -${1:-2} | cut -c1-230; tail -1 $L | cut -c1-160
