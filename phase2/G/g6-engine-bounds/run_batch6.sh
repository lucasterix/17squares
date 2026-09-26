#!/bin/zsh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
while kill -0 31475 2>/dev/null; do sleep 10; done
CASES=$($PY -c "from cases33 import CASES33; print(' '.join(CASES33))")
for V in fplus_pcsg30_B fplus_p_hc_B; do
  $PY realrun.py --var=$V ${=CASES}
done
for P in E1 Burns S007; do
  $PY est17.py fplus_pcsg30_B $P 4000 5
done
echo DONE
