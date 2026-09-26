#!/bin/sh
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/code
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
echo "pocket-top start $(date)" >> ../runs/queue2.log
/usr/bin/time -l $PY bb_tree_sample.py pocket 0.1 0.1 50.5 51.0 12 3000 > ../runs/bb_sample_pocket_top_w0.1.log 2>&1
echo "chain start $(date)" >> ../runs/queue2.log
/usr/bin/time -l $PY bb_tree_sample.py chain 0.1 0.1 50.5 54.0 4 3000 > ../runs/bb_sample_chain_w0.1.log 2>&1
echo "queue2 done $(date)" >> ../runs/queue2.log
