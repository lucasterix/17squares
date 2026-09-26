#!/bin/zsh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-strut4
cd $D
# positive controls first (must find h < 3/2): full angle at (0.03,-0.18); window at (0.03,-0.20)
nice -n 5 $PY code/counterex.py 0.03 -0.18 0.09 1.665 60 11 > logs/cx_ctl_full_u18.json 2> logs/cx_ctl_full_u18.err; echo "cx_ctl_full_u18 $?" >> logs/exit_codes_cx.txt
nice -n 5 $PY code/counterex.py 0.03 -0.20 0.52 1.23 60 12 > logs/cx_ctl_win_u20.json 2> logs/cx_ctl_win_u20.err; echo "cx_ctl_win_u20 $?" >> logs/exit_codes_cx.txt
# the certified domains (must NOT find h < 3/2)
nice -n 5 $PY code/counterex.py 0.03 -0.18 0.52 1.23 200 1 > logs/cx_D03u18.json 2> logs/cx_D03u18.err; echo "cx_D03u18 $?" >> logs/exit_codes_cx.txt
nice -n 5 $PY code/counterex.py 0.02 -0.18 0.09 1.665 150 2 > logs/cx_D02u18.json 2> logs/cx_D02u18.err; echo "cx_D02u18 $?" >> logs/exit_codes_cx.txt
echo DONE >> logs/exit_codes_cx.txt
