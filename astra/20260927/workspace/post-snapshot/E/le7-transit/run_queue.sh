#!/bin/bash
# le7-transit queue (sequential, one heavy process at a time, nice 10, threads 1). Resumable: every step skips finished work.
# Started after the passes batch; progress in logs/queue.stage.
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
echo $$ > runs/queue.pid
# wait for the passes batch to finish (poll, max 60 min)
for i in $(seq 1 720); do
  if [ -f runs/passes_batch.pid ] && ps -p $(cat runs/passes_batch.pid) > /dev/null 2>&1; then sleep 5; else break; fi
done
echo "passes2 start $(date +%T)" >> logs/queue.stage
nice -n 10 $PY code/passes_batch.py 32 300 "4.681990:4.680125,4.682716:4.680125,4.681980:4.680125,4.681990:4.681980" > logs/passes_batch2.out 2>&1
echo "wordgamma start $(date +%T)" >> logs/queue.stage
nice -n 10 $PY code/wordgamma.py runs/census.jsonl 51 0.02 runs/wordgamma.jsonl > logs/wordgamma.log 2>&1
echo "tree start $(date +%T)" >> logs/queue.stage
KL=$(cut -d, -f1-12 runs/tree_klist.txt)
if [ ! -f runs/g10tree.jsonl ]; then
  nice -n 10 $PY code/g10tree.py $KL 1/20 1/50 3 14 runs/g10tree.jsonl > logs/g10tree.log 2>&1
fi
echo "check_tree start $(date +%T)" >> logs/queue.stage
nice -n 10 $PY code/check_tree.py runs/g10tree.jsonl > logs/check_tree.log 2>&1
echo "g10bg1 ext start $(date +%T)" >> logs/queue.stage
nice -n 10 $PY code/g10bg1.py perm:7 51 151 1/20 runs/g10bg1.jsonl > logs/g10bg1_ext.log 2>&1
echo "check_bg1 start $(date +%T)" >> logs/queue.stage
nice -n 10 $PY code/check_bg1.py 3 > logs/check_bg1_final.log 2>&1
echo "done $(date +%T)" >> logs/queue.stage
