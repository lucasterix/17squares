#!/bin/zsh
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/code
for spec in "4.625 chain45 0.7071,0.3536,0" "4.6755300936 chain45 0.2072,0,0" "4.65625 e1type6 45" "4.6755300936 e1type6 45"; do
  set -- ${=spec}
  nice -n 10 $PY -u cond_chain.py $1 240 $2 $3 > ../data/more_$2_L$1_$3.log 2>&1
  echo "== $spec"; grep -h "DUALCHECK\|RESULT\|Error\|assert" ../data/more_$2_L$1_$3.log
done
echo ALLDONE
