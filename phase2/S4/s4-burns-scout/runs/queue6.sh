#!/bin/sh
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/code
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
echo "pocket full-range start $(date)" >> ../runs/queue6.log
/usr/bin/time -l $PY bb_tree_sample.py pocket 0.1 0.1 45.0 50.0 8 3000 > ../runs/bb_sample_pocket_low_w0.1.log 2>&1
echo "chain high start $(date)" >> ../runs/queue6.log
/usr/bin/time -l $PY bb_tree_sample.py chain 0.1 0.1 54.0 58.0 4 3000 > ../runs/bb_sample_chain_high_w0.1.log 2>&1
echo "queue6 done $(date)" >> ../runs/queue6.log
