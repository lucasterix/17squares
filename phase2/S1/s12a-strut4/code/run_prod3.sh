#!/bin/sh
# D03u18: (delta 3/100, umin -18/100, theta in [52/100,123/100]); both checkers, sequential
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4/code
echo "search_D03u18 0" >> ../logs/exit_codes.txt
/usr/bin/time -p $PY check1.py ../cert/cert_D03u18.npz D03u18 > ../logs/check1_D03u18.json 2> ../logs/check1_D03u18.time
echo "check1_D03u18 $?" >> ../logs/exit_codes.txt
/usr/bin/time -p $PY check2.py ../cert/cert_D03u18.npz D03u18 > ../logs/check2_D03u18.json 2> ../logs/check2_D03u18.time
echo "check2_D03u18 $?" >> ../logs/exit_codes.txt
# negative control: the D03u18 certificate must be rejected as D03u20 (weaker hypothesis) by both
$PY check1.py ../cert/cert_D03u18.npz D03u20 > ../logs/neg_check1_D03u18_D03u20.json 2>&1; echo "neg_check1_D03u18_as_D03u20 $?" >> ../logs/exit_codes_neg.txt
$PY check2.py ../cert/cert_D03u18.npz D03u20 > ../logs/neg_check2_D03u18_D03u20.json 2>&1; echo "neg_check2_D03u18_as_D03u20 $?" >> ../logs/exit_codes_neg.txt
