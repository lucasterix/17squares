#!/bin/sh
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/code
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
while pgrep -f "queue2.sh" > /dev/null; do sleep 2; done
echo "pocket-handover start $(date)" >> ../runs/queue3.log
/usr/bin/time -l $PY bb_tree_sample.py pocket 0.1 0.1 50.0 50.5 16 3000 > ../runs/bb_sample_pocket_handover_w0.1.log 2>&1
echo "chain-handover start $(date)" >> ../runs/queue3.log
/usr/bin/time -l $PY bb_tree_sample.py chain 0.1 0.1 50.25 51.0 16 3000 > ../runs/bb_sample_chain_handover_w0.1.log 2>&1
echo "queue3 done $(date)" >> ../runs/queue3.log
