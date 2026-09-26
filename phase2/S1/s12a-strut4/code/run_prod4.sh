#!/bin/sh
# D02u18: (delta 2/100, umin -18/100, theta in [9/100,333/200]); both checkers, sequential
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4/code
echo "search_D02u18 0" >> ../logs/exit_codes.txt
/usr/bin/time -p $PY check1.py ../cert/cert_D02u18.npz D02u18 > ../logs/check1_D02u18.json 2> ../logs/check1_D02u18.time
echo "check1_D02u18 $?" >> ../logs/exit_codes.txt
/usr/bin/time -p $PY check2.py ../cert/cert_D02u18.npz D02u18 > ../logs/check2_D02u18.json 2> ../logs/check2_D02u18.time
echo "check2_D02u18 $?" >> ../logs/exit_codes.txt
# negative control: the D02u18 certificate must be rejected as D02u20 (weaker hypothesis) by both
$PY check1.py ../cert/cert_D02u18.npz D02u20 > ../logs/neg_check1_D02u18_D02u20.json 2>&1; echo "neg_check1_D02u18_as_D02u20 $?" >> ../logs/exit_codes_neg.txt
$PY check2.py ../cert/cert_D02u18.npz D02u20 > ../logs/neg_check2_D02u18_D02u20.json 2>&1; echo "neg_check2_D02u18_as_D02u20 $?" >> ../logs/exit_codes_neg.txt
