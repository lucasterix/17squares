#!/bin/zsh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
CASES=$($PY -c "from cases33 import CASES33; print(' '.join(CASES33))")
for V in fplus_B p_B fplus_p_B; do
  $PY realrun.py --var=$V ${=CASES}
done
for V in base fplus_p_B fplus_B; do
  for P in E1 Burns S007; do
    $PY est17.py $V $P 10000 3
  done
done
for V in fplus_gplus_p_B gplus_B; do
  $PY realrun.py --var=$V ${=CASES}
done
$PY build_tables.py 64
for V in h fplus_p_B_h; do
  $PY realrun.py --var=$V ${=CASES}
done
for P in E1 Burns S007; do
  $PY est17.py fplus_p_B_h $P 10000 3
done
for V in fplus_gplus_B fplus gplus fplusg_B; do
  $PY realrun.py --var=$V ${=CASES}
done
echo DONE
