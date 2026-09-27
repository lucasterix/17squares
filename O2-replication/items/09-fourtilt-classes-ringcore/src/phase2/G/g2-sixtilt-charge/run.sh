#!/bin/zsh
# usage: run.sh <timeout_s> <python args...>
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge
T=$1; shift
exec perl -e 'alarm shift; exec @ARGV' $T /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python "$@"
