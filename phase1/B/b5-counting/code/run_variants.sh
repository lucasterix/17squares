#!/bin/zsh
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/code
for spec in "4.625 0.7071,0.3536,0" "4.625 1.0,0.5,0" "4.625 0.5,0,-0.5" "4.65625 0.2072,0,0" "4.65625 0.7071,0.3536,0" "4.6755300936 0.2072,0,0" "4.6755300936 0.7071,0.3536,0"; do
  set -- ${=spec}
  nice -n 10 $PY -u cond_chain.py $1 400 chain45 $2 > ../data/cond_chain45_L$1_v$2.log 2>&1
  grep -h "DUALCHECK\|RESULT" ../data/cond_chain45_L$1_v$2.log
done
echo ALLDONE
