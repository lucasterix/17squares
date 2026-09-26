#!/bin/bash
# p2-s13-semi queue 1 (sequential, one heavy process at a time)
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
while kill -0 53409 2>/dev/null; do sleep 15; done
echo "queue1 start $(date)"
/usr/bin/time $PY negctl.py > ../logs/negctl_producer.log 2>&1
/usr/bin/time $PY tamper.py > ../logs/tamper.log 2>&1
/usr/bin/time bash run_negchecks.sh > ../logs/run_negchecks.log 2>&1
/usr/bin/time $PY checkA.py level ../data/g030 27/100000 3/100 > ../logs/checkA_level_g030.log 2>&1; echo "checkA g030 exit $?" >> ../logs/exit_codes.txt
/usr/bin/time $PY checkB.py level ../data/g030 27/100000 3/100 > ../logs/checkB_level_g030.log 2>&1; echo "checkB g030 exit $?" >> ../logs/exit_codes.txt
echo "queue1 done $(date)"
