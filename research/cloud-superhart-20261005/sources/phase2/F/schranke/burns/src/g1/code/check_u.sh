#!/bin/bash
# check_u.sh RUNDIR CAP_CPU_S : independent check of a Route U / leaf certificate with sb3's check_tsb.py (exit code recorded)
G=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G2/g1-burns-pilot
PY1=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
R=$1; CERT=${3:-$R/tsb_cert.json}; NODE=${4:-$R/node.json}; ROOT=${5:-$R}
cd $G/sb3/code
nice -n 19 $PY1 $G/code/capped_run.py $2 $(( $2 * 3 )) $R/check_capped.json -- bash -c "$PY1 check_tsb.py $CERT $NODE --chains-root $ROOT > $R/check.out 2>&1; echo \$? > $R/check.rc"
echo "rc=$(cat $R/check.rc) $(tail -1 $R/check.out | cut -c1-300)"
