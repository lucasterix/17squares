#!/bin/bash
# waits for the sampling driver to finish, then runs the degree survey sequentially (one heavy process at a time)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g5-kkt-enum/src
until grep -q ALLDONE ../logs/sampling.log; do sleep 20; done
echo "queue2 start $(date)" >> ../logs/queue2.log
$PY deg_survey.py neg >> ../logs/queue2.log 2>&1
$PY deg_survey.py small 15 >> ../logs/queue2.log 2>&1
$PY deg_survey.py n17 16 >> ../logs/queue2.log 2>&1
echo "QUEUE2DONE $(date)" >> ../logs/queue2.log
