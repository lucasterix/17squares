#!/bin/zsh
# p2-s1-scout restart-2 batch 4: waits for batch3 (max 30 min), then negative controls / growth probe of the node test.
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
for i in $(seq 1 600); do grep -q BATCH3_DONE ../logs/batch3.log && break; sleep 3; done
echo "== start $(date)"
$PY negctl_growth.py
echo "== end $(date)"
echo BATCH4_DONE
