#!/bin/bash
# sequential FLOAT scouting jobs (one heavy process at a time)
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
T=/usr/bin/time
$T -p $PY -u code/relax.py C-arch L3-H > runs/relax_pocket.log 2> runs/relax_pocket.time
$T -p $PY -u code/common_box.py C-arch L3-H > runs/common_box_pocket.log 2> runs/common_box_pocket.time
for job in "C base" "L3 base" "C A" "C C" "C B" "L3 A" "L3 C" "L3 B"; do
  set -- $job
  $T -p $PY -u code/nlp.py $1 $2 >> runs/nlp_$1.log 2>> runs/nlp_$1.time
done
$T -p $PY -u code/windows.py C-full L3-full > runs/windows_full.log 2> runs/windows_full.time
$T -p $PY -u code/relax.py C-full L3-full > runs/relax_full.log 2> runs/relax_full.time
$T -p $PY -u code/common_box.py C-full L3-full > runs/common_box_full.log 2> runs/common_box_full.time
echo CHAIN1_DONE > runs/chain1.done
