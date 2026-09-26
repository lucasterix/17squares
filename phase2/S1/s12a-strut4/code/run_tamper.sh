#!/bin/sh
# negative controls on tampered certificates: every run must exit 1 (both checkers)
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4/code
while pgrep -f run_prod2.sh > /dev/null; do sleep 3; done
for spec in "TA D02" "TB D02" "TC D02" "TD D03" "TE D02u18" "TF D02" "D02 D03" ; do
  set -- $spec
  f=../cert/tamper_$1.npz; [ "$1" = "D02" ] && f=../cert/cert_D02.npz
  $PY check1.py $f $2 > ../logs/neg_check1_$1_$2.json 2>&1; echo "neg_check1_$1_as_$2 $?" >> ../logs/exit_codes_neg.txt
  $PY check2.py $f $2 > ../logs/neg_check2_$1_$2.json 2>&1; echo "neg_check2_$1_as_$2 $?" >> ../logs/exit_codes_neg.txt
done
