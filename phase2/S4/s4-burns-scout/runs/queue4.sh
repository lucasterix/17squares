#!/bin/sh
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/code
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
while pgrep -f "bb_tree_sample.py chain 0.1" > /dev/null; do sleep 2; done
echo "pocket w0.2 start $(date)" >> ../runs/queue4.log
/usr/bin/time -l $PY bb_tree_sample.py pocket 0.2 0.2 49.5 50.5 4 2000 > ../runs/bb_sample_pocket_w0.2.log 2>&1
echo "chain w0.2 start $(date)" >> ../runs/queue4.log
/usr/bin/time -l $PY bb_tree_sample.py chain 0.2 0.2 50.5 51.0 4 2000 > ../runs/bb_sample_chain_w0.2.log 2>&1
echo "queue4 done $(date)" >> ../runs/queue4.log
