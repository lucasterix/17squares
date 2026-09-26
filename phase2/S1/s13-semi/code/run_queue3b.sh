#!/bin/bash
# p2-s13-semi queue 3b: waits for the sentinel "queue2 done" in ../logs/queue2.log (never on foreign PIDs), then
# resumes the node-side D = 1/20 run (profile D05) and runs the extra DL-forge control TD.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
until grep -q "queue2 done" ../logs/queue2.log 2>/dev/null; do sleep 20; done
echo "queue3b start $(date)"
/usr/bin/time $PY bb05.py main05 0 20000 >> ../logs/bb_main05.log 2>&1
/usr/bin/time $PY checkA.py leaves ../data/main05 0 --profile D05 > ../logs/checkA_leaves_main05.log 2>&1; echo "checkA main05 exit $?" >> ../logs/exit_codes.txt
/usr/bin/time $PY checkB.py leaves ../data/main05 0 --profile D05 > ../logs/checkB_leaves_main05.log 2>&1; echo "checkB main05 exit $?" >> ../logs/exit_codes.txt
bash run_negchecks2.sh
echo "queue3b done $(date)"
