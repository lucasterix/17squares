#!/bin/sh
# sequential queue (one heavy process at a time): wait for nlp B, then C, common_box_check, s42_proto
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/code
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
n=0
while ! grep -q "^cpu" ../runs/nlp_B.log 2>/dev/null; do sleep 5; n=$((n+1)); if [ $n -gt 720 ]; then echo "timeout waiting B" >> ../runs/queue.log; exit 1; fi; done
echo "C start $(date)" >> ../runs/queue.log
/usr/bin/time -l $PY nlp_tests.py C > ../runs/nlp_C.log 2>&1
echo "check start $(date)" >> ../runs/queue.log
/usr/bin/time -l $PY common_box_check.py 0.20 0.215 0.23 > ../runs/common_box_check.log 2>&1
echo "proto start $(date)" >> ../runs/queue.log
/usr/bin/time -l $PY s42_proto.py 0.2 250 48 54 > ../runs/s42_proto.log 2>&1
echo "queue done $(date)" >> ../runs/queue.log
