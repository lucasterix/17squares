#!/bin/zsh
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/code
for spec in "4.623320343559643 e1type6 45" "4.675530093604551 e1chain 0" "4.647171765431857 e1type6 47.5" "4.677530093604551 e1type6 50.1950410202322"; do
  set -- ${=spec}
  nice -n 10 $PY -u cond_chain.py $1 300 $2 $3 > ../data/cond_$2_L$1_th$3.log 2>&1
  echo "== $spec"; grep -h "fixed squares OK\|DUALCHECK\|RESULT\|Error\|assert" ../data/cond_$2_L$1_th$3.log
done
echo ALLDONE
