#!/bin/zsh
# p2-s1-scout restart-2 batch 3 (sequential; waits for batch2, max 25 min): 3-dim alternative P14 and D=0.03 fallback.
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
for i in $(seq 1 500); do grep -q BATCH2_DONE ../logs/batch2.log && break; sleep 3; done
echo "== start $(date)"
echo "== hscan_all P14(t0,t8,t7) D=0.05 rings 0.012,0.025,0.05 (6 coord dirs)"
$PY hscan_all.py "P14(t0,t8,t7)" 0.012,0.025,0.05 0 0.05 ../data/hscan_all_P14_D05.jsonl 1.05 0
echo "== hscan_all P13 D=0.03 rings 0.012,0.03 (8 coord dirs)"
$PY hscan_all.py "P13(t0,t3,t8,t7)" 0.012,0.03 0 0.03 ../data/hscan_all_P13_D03.jsonl 1.05 0
echo "== end $(date)"
echo BATCH3_DONE
