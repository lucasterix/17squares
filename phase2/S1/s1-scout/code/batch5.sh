#!/bin/zsh
# p2-s1-scout restart-2 batch 5: waits for batch4 (max 30 min); central box for the delta*=0.03 fallback.
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
for i in $(seq 1 600); do grep -q BATCH4_DONE ../logs/batch4.log && break; sleep 3; done
echo "== start $(date)"
echo "== central D=0.03 h=0.01 (actual Hessian x1.05)"; HACT=1 HINF=1.05 $PY central.py "P13(t0,t3,t8,t7)" 0.03 0.01 all 29,13,21,5,31,15 | tail -1
echo "== end $(date)"
echo BATCH5_DONE
