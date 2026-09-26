#!/bin/bash
# UNIT TEST of the rule-8 alert path with a FAKE threshold U'=4.70 (true U untouched in admit.compare_U).
# Writes only to C/calib/alerttest_* ; must produce an alert file whose exact verdict is ABOVE_U (E1-type config
# is below 4.70 but above the true U), and must stop the worker via the test STOP file.
C=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2
export C1_ALERT_PATH=$C/calib/alerttest_ALERT.md C1_STOP_PATH=$C/calib/alerttest_STOP C1_U_OVERRIDE=4.7072
rm -f $C1_ALERT_PATH $C1_STOP_PATH
nice -n 10 /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python $C/code/worker.py --tag alerttest3 --n 17 --rec 4.7072 --hittol 1e-7 --seedbase 5001 --maxchains 3 --engine v1
echo "exit $?"; ls -la $C/calib/alerttest_* ; grep -m3 "exact admission\|float side" $C1_ALERT_PATH
