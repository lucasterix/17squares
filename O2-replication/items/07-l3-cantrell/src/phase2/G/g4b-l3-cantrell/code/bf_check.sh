#!/bin/bash
# after bf_run.sh: pause the L3 far-family primary again, run the bisector checker (full mode) and its negative controls,
# then resume the far run.
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
for k in $(seq 1 1000); do [ -f $D/runs/bf_run.done ] && break; sleep 5; done
FP=$(cat $D/runs/far_family_l3.pid)
kill -STOP $FP && echo "paused far L3 $FP for bf check $(date)" >> $D/runs/bf_run.log
cd $D/checker
/usr/bin/time -p ./check_l3_bf $D/cert/l3bf_49_50_355_365.jsonl > $D/runs/check_l3bf.log 2> $D/runs/check_l3bf.err; echo "exit $?" >> $D/runs/check_l3bf.log
$PY $D/code/nc_bf.py $D/checker/check_l3_bf $D/cert/l3bf_49_50_355_365.jsonl $D/cert/l3_t4950_g3600.jsonl > $D/runs/nc_bf.log 2>&1
kill -CONT $FP && echo "resumed far L3 $FP after bf check $(date)" >> $D/runs/bf_run.log
echo BFCHECK_DONE > $D/runs/bf_check.done
