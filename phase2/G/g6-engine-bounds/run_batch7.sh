#!/bin/zsh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
while kill -0 46293 2>/dev/null; do sleep 10; done
$PY depthprof.py n10_8x0_2x45_e2_v fplus_B fplus_p_B fplus_pcs_B
$PY depthprof.py n8_5x0_3x20fix_e2_v fplus_B fplus_p_B fplus_pcs_B
for V in base fplus_p_B fplus_pcsg30_B; do
  $PY levels17.py $V E1 10 900
done
echo DONE
