#!/bin/zsh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
while kill -0 24601 2>/dev/null; do sleep 5; done
CASES=$($PY -c "from cases33 import CASES33; print(' '.join(CASES33))")
for V in fplus_B fplus_gplus_B; do
  $PY realrun.py --var=$V ${=CASES}
done
for V in base fplus_B fplus_gplus_B; do
  for P in E1 Burns S007; do
    $PY est17.py $V $P 10000 3
  done
done
for V in gplus fplus; do
  $PY realrun.py --var=$V ${=CASES}
done
$PY build_tables.py 64
for V in h fplus_gplus_B_h; do
  $PY realrun.py --var=$V ${=CASES}
done
for P in E1 Burns S007; do
  $PY est17.py fplus_gplus_B_h $P 10000 3
done
$PY realrun.py --var=fplusg_B ${=CASES}
echo DONE
