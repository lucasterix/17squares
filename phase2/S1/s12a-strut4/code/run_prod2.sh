#!/bin/sh
# production: D03 search (weights W_a) + both checkers on D02 and D03; exit codes to ../logs/exit_codes.txt
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4/code
while pgrep -f run_prod1.sh > /dev/null; do sleep 3; done
WTS=2.2,2.2,2.0,2.2,2.2,1.6,2.0,2.0,1.8 /usr/bin/time -p $PY search.py 0.03 -0.16 ../cert/cert_D03.npz 3000000 0.52 1.23 > ../logs/search_D03.log 2>../logs/search_D03.err
echo "search_D03 $?" >> ../logs/exit_codes.txt
for spec in "D02 cert_D02" "D03 cert_D03"; do
  set -- $spec
  /usr/bin/time -p $PY check1.py ../cert/$2.npz $1 > ../logs/check1_$1.json 2> ../logs/check1_$1.time
  echo "check1_$1 $?" >> ../logs/exit_codes.txt
  /usr/bin/time -p $PY check2.py ../cert/$2.npz $1 > ../logs/check2_$1.json 2> ../logs/check2_$1.time
  echo "check2_$1 $?" >> ../logs/exit_codes.txt
done
