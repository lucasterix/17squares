#!/bin/sh
# usage: loop_worker.sh QUEUE k K OUTDIR ITER   -- repeats checkpointed 1100 s worker runs (each killed at 1180 s)
Q=$1; K1=$2; KK=$3; OUT=$4; IT=$5
i=0
while [ $i -lt $IT ]; do
  perl -e 'alarm shift; exec @ARGV' 1180 /opt/homebrew/bin/python3 cert/fd_sched.py work $Q $K1 $KK $OUT 240 >> $OUT/log_$K1.txt 2>&1
  n=$(cat $OUT/done_*.txt 2>/dev/null | wc -l)
  tot=$(/opt/homebrew/bin/python3 -c "import json;print(len(json.load(open('$Q'))))")
  if [ $n -ge $tot ]; then break; fi
  i=$((i+1))
done
