#!/bin/bash
# p2-s13-semi queue 3: node side at D = 1/20 (profile D05; type side not available beyond 0.034 -> conditional/informational)
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
while kill -0 66526 2>/dev/null; do sleep 15; done
echo "queue3 start $(date)"
/usr/bin/time $PY hess_arb.py 1 20 > ../logs/hess_arb_1_20.log 2>&1
/usr/bin/time $PY central05.py main05 0 > ../logs/central05_main05.log 2>&1
/usr/bin/time $PY checkA.py central ../cert/central05_main05 0 1/100 --profile D05 > ../logs/checkA_central05.log 2>&1; echo "checkA central05 exit $?" >> ../logs/exit_codes.txt
/usr/bin/time $PY checkB.py central ../cert/central05_main05 0 1/100 --profile D05 > ../logs/checkB_central05.log 2>&1; echo "checkB central05 exit $?" >> ../logs/exit_codes.txt
/usr/bin/time $PY bb05.py main05 0 20000 > ../logs/bb_main05.log 2>&1
/usr/bin/time $PY checkA.py leaves ../data/main05 0 --profile D05 > ../logs/checkA_leaves_main05.log 2>&1; echo "checkA main05 exit $?" >> ../logs/exit_codes.txt
/usr/bin/time $PY checkB.py leaves ../data/main05 0 --profile D05 > ../logs/checkB_leaves_main05.log 2>&1; echo "checkB main05 exit $?" >> ../logs/exit_codes.txt
echo "queue3 done $(date)"
