#!/bin/bash
# usage: launch.sh <logname> <worker args...>   (nohup, nice +10, thread limits)
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
C=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C
LOG=$1; shift
cd $C/code
nohup nice -n 10 /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python $C/code/worker.py "$@" > $C/logs/$LOG.log 2>&1 &
echo $! > $C/logs/$LOG.pid
echo "launched $LOG pid $(cat $C/logs/$LOG.pid)"
