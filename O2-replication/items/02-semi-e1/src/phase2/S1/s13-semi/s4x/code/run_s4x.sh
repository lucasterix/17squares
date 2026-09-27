#!/bin/bash
# p2-s13-semi extension S4X (27 Sep 2026): STRUT-4 per configuration (s12a Theorem 2) for the domain
# D034 = (17/500, -4/25, [13/25, 123/100]) with s12a's own producer and two checkers (copied verbatim; the checkers
# only gained the domain lines D034 and the control domains D035, D034u20). Same weights/settings as s12a's D03 run.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
EX=../logs/exit_codes.txt
echo "s4x start $(date)"
WTS=2.2,2.2,2.0,2.2,2.2,1.6,2.0,2.0,1.8 /usr/bin/time -p $PY search.py 0.034 -0.16 ../cert/cert_D034.npz 8000000 0.52 1.23 > ../logs/search_D034.log 2> ../logs/search_D034.err
echo "search_D034 $?" >> $EX
/usr/bin/time -p $PY check1.py ../cert/cert_D034.npz D034 > ../logs/check1_D034.json 2> ../logs/check1_D034.time; echo "check1_D034 $?" >> $EX
/usr/bin/time -p $PY check2.py ../cert/cert_D034.npz D034 > ../logs/check2_D034.json 2> ../logs/check2_D034.time; echo "check2_D034 $?" >> $EX
echo "s4x done $(date)"
