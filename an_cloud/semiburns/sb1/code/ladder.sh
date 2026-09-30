#!/bin/bash
# usage: ladder.sh NAME spec1 spec2 ...   (runs sequentially, nice 19, 1 process)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/code
NAME=$1; shift
for s in "$@"; do
  tag=$(echo "$NAME"_"$s" | tr ',.' '__')
  nice -n 19 /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python explore.py $tag $s ${NRAND:-20} 1 ${NHOP:-20} >> ../runs/$NAME.log 2>&1
done
echo DONE >> ../runs/$NAME.log
