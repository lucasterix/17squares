#!/bin/zsh
# stage 1: wait for far_pocket, then far_chain (final), near_chain, near_pocket, near_lo, near_hi (sequential, nice 5)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s16-e1open/code
while kill -0 72761 2>/dev/null; do sleep 5; done
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
for d in far_chain near_chain near_pocket near_lo near_hi; do
  rm -f ../cert/$d.jsonl
  /usr/bin/time -p nice -n 5 $PY run_roots.py $d ../cert/$d.jsonl --maxnodes 20000 > ../runs/$d.log 2> ../runs/$d.time
done
echo STAGE1_DONE > ../runs/stage1.done
