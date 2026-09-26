#!/bin/zsh
# p2-s1-scout restart-2 batch 2 (sequential, one heavy process): waits for batch_bisect_all to finish (max 20 min).
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
for i in $(seq 1 400); do grep -q BATCH_DONE ../logs/batch_bisect_all.log && break; sleep 3; done
echo "== start $(date)"
P="P13(t0,t3,t8,t7)"
echo "== central D=0.05 h=0.009 (actual Hessian x1.05)"; HACT=1 HINF=1.05 $PY central.py "$P" 0.05 0.009 all 29,13,21,5,31,15 | tail -1
echo "== hscan_all P13 D=0.05 rings 0.012,0.025,0.05 (8 coord dirs + 2 random)"
$PY hscan_all.py "$P" 0.012,0.025,0.05 2 0.05 ../data/hscan_all_P13_D05.jsonl 1.05 0
echo "== end $(date)"
echo BATCH2_DONE
