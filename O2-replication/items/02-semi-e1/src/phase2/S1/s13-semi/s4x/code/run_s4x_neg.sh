#!/bin/bash
# p2-s13-semi extension S4X: negative controls for cert_D034 with both s12a checkers (expected exit 1 everywhere).
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
OUT=../logs/exit_codes_neg.txt
: > $OUT
echo "s4x neg start $(date)"
$PY tamper_x.py > ../logs/tamper_x.log 2>&1 || { echo "tamper_x failed"; exit 2; }
run() {  # name cert domain
  for ck in check1 check2; do
    /usr/bin/time -p $PY $ck.py $2 $3 > ../logs/neg_${ck}_$1.json 2> ../logs/neg_${ck}_$1.time; ec=$?
    if [ "$ec" == "1" ]; then st=PASS; else st=FAIL; fi
    echo "$1 $ck expected=1 exit=$ec $st" >> $OUT
  done
}
run XTE_as_D034u20 ../cert/tamper_XTE.npz D034u20
run XTA ../cert/tamper_XTA.npz D034
run XTB ../cert/tamper_XTB.npz D034
run XTC ../cert/tamper_XTC.npz D034
run D034_as_D035 ../cert/cert_D034.npz D035
echo "s4x neg done $(date)"
